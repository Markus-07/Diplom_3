import time
from selenium.common.exceptions import StaleElementReferenceException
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
    def get_all_time_counter(self):
        return int(self.get_text(Locators.ALL_TIME_COUNTER).replace(" ", ""))

    def get_today_counter(self):
        return int(self.get_text(Locators.TODAY_COUNTER).replace(" ", ""))

    def wait_counter_increased(self, getter, before, timeout=20):
        self.wait(timeout).until(
            lambda d: getter() > before)

    def work_list_numbers(self, timeout=20):
        """Номера заказов в работе. Лента живёт по websocket и перестраивает
        DOM, когда приходит новый заказ, поэтому читаем с повторами."""
        last_error = None
        for _ in range(5):
            try:
                items = self.find_all(Locators.WORK_LIST_ITEMS, timeout)
                return [item.text.lstrip("0") for item in items]
            except StaleElementReferenceException as e:
                last_error = e
                time.sleep(1)
        raise last_error
