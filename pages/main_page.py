import time
from selenium.webdriver import ActionChains
from pages.base_page import BasePage

# Регистронезависимый contains: вёрстка пишет и «Лента заказов», и «Лента Заказов»
_CI = ("translate(text(), "
       "'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ', "
       "'абвгдеёжзийклмнопрстуфхцчшщъыьэюя')")


class Locators:
    CONSTRUCTOR_TAB = ("xpath",
                       f"//p[contains({_CI}, 'конструктор')]")
    ORDER_FEED_TAB = ("xpath",
                      f"//p[contains({_CI}, 'лента заказов')]")
    INGREDIENTS = (
        ("xpath", "//a[contains(@class, 'BurgerIngredient')]"),
        ("xpath", "//ul//a[.//img]"),
    )
    BASKET = (
        ("xpath", "//section[contains(@class, 'BurgerConstructor')]"),
        ("xpath", "//*[contains(text(), 'Перетяните булочку сюда')]"),
    )
    ADD_BUTTON = ("xpath", "//button[contains(., 'Добавить')]")
    COUNTER = ("xpath", ".//p[contains(@class, 'counter__num')]")
    MODAL_TITLE = ("xpath",
                   "//*[contains(text(), 'Детали ингредиента')]")
    MODAL_CLOSE = ("xpath", "//button[contains(@class, 'Modal_modal__close')]")


class MainPage(BasePage):
    def _first_present(self, variants, timeout=None):
        last_error = None
        for locator in variants:
            try:
                return self.find_clickable(locator, timeout)
            except Exception as e:
                last_error = e
        raise last_error

    def _first_located(self, variants, timeout=10):
        """Первый найденный элемент из списка вариантов локаторов."""
        last_error = None
        for locator in variants:
            try:
                return self.find(locator, timeout)
            except Exception as e:
                last_error = e
        raise last_error

    def _first_visible(self, variants, timeout=10):
        for locator in variants:
            if self.is_visible(locator, timeout):
                return True
        return False

    def _first_click(self, variants, timeout=None):
        """Клик по первому найденному элементу; при оверлее — через JS."""
        element = self._first_present(variants, timeout)
        try:
            element.click()
        except Exception:
            self.js_click(element)

    def click_constructor(self):
        self.click(Locators.CONSTRUCTOR_TAB)

    def click_order_feed(self):
        self.click(Locators.ORDER_FEED_TAB)

    def is_constructor_visible(self):
        return self._first_visible(Locators.BASKET)

    def open_ingredient_details(self):
        self._first_click(Locators.INGREDIENTS)

    def is_details_modal_visible(self):
        return self.is_visible(Locators.MODAL_TITLE)

    def is_details_modal_closed(self):
        return self.is_hidden(Locators.MODAL_TITLE, timeout=10)

    def close_details_modal(self):
        # Три способа на выбор: крестик, Escape, клик по оверлею
        try:
            self.click(Locators.MODAL_CLOSE)
        except Exception:
            pass
        if self.is_visible(Locators.MODAL_TITLE, timeout=3):
            self.press_escape()
        if self.is_visible(Locators.MODAL_TITLE, timeout=3):
            try:
                self.driver.find_element(
                    "xpath",
                    "//div[contains(@class, 'Modal_modal_overlay')]"
                ).click()
            except Exception:
                pass

    def get_ingredient_counter(self):
        card = self._first_present(Locators.INGREDIENTS)
        return int(card.find_element(*Locators.COUNTER).text)

    def _counter_grew(self, before):
        try:
            return self.get_ingredient_counter() > before
        except Exception:
            return False

    def _js_drag_and_drop(self, source, target):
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

    def add_ingredient_to_basket(self):
        before = self.get_ingredient_counter()

        # Способ 1: обычное перетаскивание (работает в Chrome)
        try:
            ingredient = self._first_present(Locators.INGREDIENTS)
            basket = self._first_located(Locators.BASKET)
            ActionChains(self.driver).drag_and_drop(
                ingredient, basket).perform()
            time.sleep(1)
        except Exception:
            pass
        if self._counter_grew(before):
            return

        # Способ 2: JS-имитация HTML5 drag-and-drop (работает в Firefox)
        try:
            ingredient = self._first_present(Locators.INGREDIENTS)
            basket = self._first_located(Locators.BASKET)
            self._js_drag_and_drop(ingredient, basket)
            time.sleep(1)
        except Exception:
            pass
        if self._counter_grew(before):
            return

        # Способ 3: через модальное окно — клик по ингредиенту и «Добавить»
        self._first_click(Locators.INGREDIENTS)
        self._first_click([Locators.ADD_BUTTON], timeout=10)
        self.close_details_modal()
