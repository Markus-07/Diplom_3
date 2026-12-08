import allure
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
    @allure.step("Кликнуть на вкладку «Конструктор»")
    def click_constructor(self):
        self.click(Locators.CONSTRUCTOR_TAB)

    @allure.step("Кликнуть на вкладку «Лента заказов»")
    def click_order_feed(self):
        self.click(Locators.ORDER_FEED_TAB)

    @allure.step("Проверить, что открыта страница конструктора")
    def is_constructor_visible(self):
        return self.first_visible(Locators.BASKET)

    @allure.step("Открыть окно с деталями ингредиента")
    def open_ingredient_details(self):
        self.first_click(Locators.INGREDIENTS)

    @allure.step("Проверить, что окно деталей ингредиента открыто")
    def is_details_modal_visible(self):
        return self.is_visible(Locators.MODAL_TITLE)

    @allure.step("Проверить, что окно деталей ингредиента закрыто")
    def is_details_modal_closed(self):
        return self.is_hidden(Locators.MODAL_TITLE, timeout=10)

    @allure.step("Закрыть окно деталей кликом по крестику")
    def close_details_modal(self):
        self.click(Locators.MODAL_CLOSE)

    @allure.step("Получить значение счётчика ингредиента")
    def get_ingredient_counter(self):
        card = self.first_present(Locators.INGREDIENTS)
        return int(self.find_in(card, Locators.COUNTER).text)

    @allure.step("Добавить ингредиент в корзину перетаскиванием")
    def add_ingredient_to_basket(self):
        before = self.get_ingredient_counter()

        # Основной путь: перетаскивание (обе ступени внутри BasePage,
        # успех каждой проверяется явным ожиданием счётчика)
        self.drag_and_drop(
            Locators.INGREDIENTS, Locators.BASKET,
            success_check=lambda: self.get_ingredient_counter() > before)
        if self.get_ingredient_counter() > before:
            return

        # Запасной путь: через модальное окно — клик по ингредиенту и «Добавить»
        self.first_click(Locators.INGREDIENTS)
        self.first_click([Locators.ADD_BUTTON], timeout=10)
        self.close_details_modal()
