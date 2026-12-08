from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
)
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import allure


class BasePage:
    DEFAULT_TIMEOUT = 20

    def __init__(self, driver):
        self.driver = driver

    @allure.step("Ожидание с таймаутом {timeout} секунд")
    def wait(self, timeout=None):
        return WebDriverWait(self.driver, timeout or self.DEFAULT_TIMEOUT)

    @allure.step("Открыть страницу {url}")
    def open(self, url):
        self.driver.get(url)

    @allure.step("Найти элемент по локатору {locator}")
    def find(self, locator, timeout=None):
        return self.wait(timeout).until(
            EC.presence_of_element_located(locator))

    @allure.step("Найти все элементы по локатору {locator}")
    def find_all(self, locator, timeout=None):
        return self.wait(timeout).until(
            EC.presence_of_all_elements_located(locator))

    @allure.step("Дождаться кликабельности элемента {locator}")
    def find_clickable(self, locator, timeout=None):
        return self.wait(timeout).until(
            EC.element_to_be_clickable(locator))

    @allure.step("Найти первый элемент из списка вариантов локаторов")
    def first_present(self, variants, timeout=None):
        """Первый найденный элемент из списка вариантов локаторов."""
        last_error = None
        for locator in variants:
            try:
                return self.find(locator, timeout)
            except Exception as e:
                last_error = e
        raise last_error

    @allure.step("Проверить видимость первого элемента из списка вариантов")
    def first_visible(self, variants, timeout=None):
        for locator in variants:
            if self.is_visible(locator, timeout):
                return True
        return False

    @allure.step("Кликнуть по первому найденному элементу из вариантов")
    def first_click(self, variants, timeout=None):
        """Клик по первому найденному элементу; при оверлее — через JS."""
        element = self.first_present(variants, timeout)
        try:
            element.click()
        except ElementClickInterceptedException:
            self.js_click(element)

    @allure.step("Найти элемент {locator} внутри родительского элемента")
    def find_in(self, parent, locator):
        """Поиск элемента внутри родительского элемента."""
        return parent.find_element(*locator)

    @allure.step("Закрыть модальное окно клавишей Escape")
    def press_escape(self):
        """Закрывает модальное окно клавишей Escape."""
        try:
            self.driver.find_element(
                "tag name", "body").send_keys(Keys.ESCAPE)
        except Exception:
            pass

    @allure.step("Кликнуть через JavaScript по элементу {element_or_locator}")
    def js_click(self, element_or_locator, timeout=None):
        """Клик через JavaScript — обходит перекрывающие оверлеи."""
        if isinstance(element_or_locator, tuple):
            element = self.find(element_or_locator, timeout)
        else:
            element = element_or_locator
        self.driver.execute_script("arguments[0].click();", element)

    @allure.step("Кликнуть по элементу {locator}")
    def click(self, locator, timeout=None):
        element = self.find_clickable(locator, timeout)
        try:
            element.click()
        except ElementClickInterceptedException:
            # Элемент перекрыт оверлеем: пробуем закрыть модалку и
            # кликнуть снова, в крайнем случае кликаем через JavaScript
            try:
                self.press_escape()
                self.find_clickable(locator, 5).click()
            except ElementClickInterceptedException:
                self.js_click(element)

    @allure.step("Проверить видимость элемента {locator}")
    def is_visible(self, locator, timeout=None):
        try:
            self.wait(timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    @allure.step("Проверить, что элемент {locator} скрыт")
    def is_hidden(self, locator, timeout=None):
        """True, когда элемент исчез или никогда не был в DOM."""
        try:
            self.wait(timeout).until(
                EC.invisibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    @allure.step("Получить текст элемента {locator}")
    def get_text(self, locator, timeout=None):
        return self.find(locator, timeout).text

    @allure.step("Получить тексты всех элементов {locator}")
    def texts(self, locator, timeout=None):
        """Тексты всех элементов; переживает перестройку DOM (websocket)."""
        wait = WebDriverWait(
            self.driver,
            timeout or self.DEFAULT_TIMEOUT,
            ignored_exceptions=(StaleElementReferenceException,))

        def read_texts(_driver):
            try:
                items = self.find_all(locator, timeout=2)
                return [item.text for item in items]
            except TimeoutException:
                # Список ещё пуст — продолжаем ждать внутри ожидания
                return False

        return wait.until(read_texts)

    @allure.step("Проверить успешность перетаскивания")
    def _drag_ok(self, success_check, timeout=3):
        if success_check is None:
            return False
        try:
            self.wait(timeout).until(lambda d: success_check())
            return True
        except TimeoutException:
            return False


    @allure.step("Перетащить элемент {source_locator} на {target_locator}")
    def drag_and_drop(self, source_locator, target_locator, success_check=None):
        """HTML5 drag-and-drop: сначала ActionChains (Chrome), затем
        JS-имитация drag-событий (Firefox). Успех каждой ступени ждём
        явным ожиданием через success_check — вместо time.sleep."""
        source = self.first_present(source_locator)
        target = self.first_present(target_locator)

        # Способ 1: нативное перетаскивание (работает в Chrome)
        try:
            ActionChains(self.driver).drag_and_drop(source, target).perform()
        except Exception:
            pass
        if self._drag_ok(success_check):
            return

        # Способ 2: JS-имитация HTML5 drag-and-drop (работает в Firefox)
        source = self.first_present(source_locator)
        target = self.first_present(target_locator)
        self.driver.execute_script("""
            const src = arguments[0], tgt = arguments[1];
            const dt = new DataTransfer();
            src.dispatchEvent(new DragEvent('dragstart',
                {dataTransfer: dt, bubbles: true}));
            tgt.dispatchEvent(new DragEvent('dragover',
                {dataTransfer: dt, bubbles: true, cancelable: true}));
            tgt.dispatchEvent(new DragEvent('drop',
                {dataTransfer: dt, bubbles: true}));
            src.dispatchEvent(new DragEvent('dragend',
                {dataTransfer: dt, bubbles: true}));
        """, source, target)
        self._drag_ok(success_check)

    @allure.step("Получить текущий URL")
    def get_current_url(self):
        return self.driver.current_url
