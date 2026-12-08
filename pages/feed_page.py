import allure
from pages.base_page import BasePage

# Стенд пишет «за все время» или «за всё время» — переводим ё в е перед сравнением
_YO = ("translate(text(), 'Ёё', 'Ее')")


class Locators:
    ALL_TIME_COUNTER = ("xpath",
                        f"//p[contains({_YO}, 'Выполнено за все время')]"
                        "/following-sibling::p")
    TODAY_COUNTER = ("xpath",
                     "//p[contains(text(), 'Выполнено за сегодня')]"
                     "/following-sibling::p")
    WORK_LIST_ITEMS = ("xpath",
                       "//p[contains(text(), 'В работе')]"
                       "/following-sibling::ul//li")


class FeedPage(BasePage):
    WAIT_ORDER_IN_WORK = 20

    @allure.step("Получить значение счётчика «Выполнено за всё время»")
    def get_all_time_counter(self):
        return int(self.get_text(Locators.ALL_TIME_COUNTER).replace(" ", ""))

    @allure.step("Получить значение счётчика «Выполнено за сегодня»")
    def get_today_counter(self):
        return int(self.get_text(Locators.TODAY_COUNTER).replace(" ", ""))

    @allure.step("Дождаться увеличения счётчика больше {before}")
    def wait_counter_increased(self, getter, before, timeout=20):
        self.wait(timeout).until(
            lambda d: getter() > before)

    @allure.step("Дождаться появления номера заказа {expected} в разделе «В работе»")
    def wait_order_in_work(self, expected, timeout=None):
        self.wait(timeout or self.WAIT_ORDER_IN_WORK).until(
            lambda d: expected in self.work_list_numbers())

    @allure.step("Получить номера заказов в разделе «В работе»")
    def work_list_numbers(self, timeout=20):
        """Номера заказов в работе. Лента живёт по websocket и перестраивает
        DOM, texts() в BasePage переживает обновление без пауз."""
        return [number.lstrip("0")
                for number in self.texts(Locators.WORK_LIST_ITEMS, timeout)]
