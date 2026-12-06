import time
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
)
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    DEFAULT_TIMEOUT = 20

    def __init__(self, driver):
        self.driver = driver

    def wait(self, timeout=None):
        return WebDriverWait(self.driver, timeout or self.DEFAULT_TIMEOUT)

    def open(self, url):
        self.driver.get(url)

    def find(self, locator, timeout=None):
        return self.wait(timeout).until(
            EC.presence_of_element_located(locator))

    def find_all(self, locator, timeout=None):
        return self.wait(timeout).until(
            EC.presence_of_all_elements_located(locator))

    def find_clickable(self, locator, timeout=None):
        return self.wait(timeout).until(
            EC.element_to_be_clickable(locator))

    def press_escape(self):
        """Закрывает модальное окно клавишей Escape."""
        try:
            self.driver.find_element(
                "tag name", "body").send_keys(Keys.ESCAPE)
        except Exception:
            pass

    def js_click(self, element_or_locator, timeout=None):
        """Клик через JavaScript — обходит перекрывающие оверлеи."""
        if isinstance(element_or_locator, tuple):
            element = self.find(element_or_locator, timeout)
        else:
            element = element_or_locator
        self.driver.execute_script("arguments[0].click();", element)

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

    def is_visible(self, locator, timeout=None):
        try:
            self.wait(timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def is_hidden(self, locator, timeout=None):
        """True, когда элемент исчез или никогда не был в DOM."""
        try:
            self.wait(timeout).until(
                EC.invisibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def get_text(self, locator, timeout=None):
        return self.find(locator, timeout).text

    def texts(self, locator, timeout=None, retries=5):
        """Тексты всех элементов; переживает перестройку DOM (websocket)."""
        last_error = None
        for _ in range(retries):
            try:
                items = self.find_all(locator, timeout)
                return [item.text for item in items]
            except StaleElementReferenceException as e:
                last_error = e
                time.sleep(1)
        raise last_error

    def get_current_url(self):
        return self.driver.current_url
