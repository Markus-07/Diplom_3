import allure
from data import MAIN_URL, FEED_URL
from pages.main_page import MainPage


@allure.epic("Основная функциональность")
@allure.feature("Конструктор")
class TestMainFunctionality:

    @allure.title("Переход по клику на «Конструктор»")
    def test_go_to_constructor(self, driver):
        page = MainPage(driver)
        page.open(MAIN_URL)
        page.click_order_feed()
        page.click_constructor()
        assert page.is_constructor_visible(), \
            "После клика на «Конструктор» не открылась страница конструктора"
        assert page.get_current_url() == MAIN_URL, \
            f"URL не вернулся на конструктор: {page.get_current_url()}"

    @allure.title("Переход по клику на раздел «Лента заказов»")
    def test_go_to_order_feed(self, driver):
        page = MainPage(driver)
        page.open(MAIN_URL)
        page.click_order_feed()
        assert page.get_current_url() == FEED_URL, \
            f"После клика на «Лента заказов» не открылся раздел ленты: " \
            f"{page.get_current_url()}"

    @allure.title("Всплывающее окно с деталями ингредиента появляется по клику")
    def test_ingredient_modal_appears(self, driver):
        page = MainPage(driver)
        page.open(MAIN_URL)
        page.open_ingredient_details()
        assert page.is_details_modal_visible(), \
            "Окно с деталями ингредиента не открылось"

    @allure.title("Всплывающее окно закрывается кликом по крестику")
    def test_ingredient_modal_closes(self, driver):
        page = MainPage(driver)
        page.open(MAIN_URL)
        page.open_ingredient_details()
        page.close_details_modal()
        assert page.is_details_modal_closed(), \
            "Окно с деталями не закрылось после клика по крестику"

    @allure.title("Счётчик ингредиента увеличивается при добавлении в заказ")
    def test_ingredient_counter_increases(self, driver):
        page = MainPage(driver)
        page.open(MAIN_URL)
        before = page.get_ingredient_counter()
        page.add_ingredient_to_basket()
        after = page.get_ingredient_counter()
        assert after > before, \
            f"Счётчик не увеличился: было {before}, стало {after}"
