import allure
from selenium.webdriver.support.ui import WebDriverWait
import api
from data import FEED_URL
from pages.feed_page import FeedPage

# Лента обновляется по websocket, номер приходит с задержкой
WAIT_ORDER_IN_WORK = 20


@allure.epic("Основная функциональность")
@allure.feature("Лента заказов")
class TestOrderFeed:

    @allure.title("Счётчик «Выполнено за всё время» увеличивается после нового заказа")
    def test_all_time_counter_increases(self, logged_in_driver, user):
        feed = FeedPage(logged_in_driver)
        feed.open(FEED_URL)
        before = feed.get_all_time_counter()
        api.create_order(user["token"])
        feed.wait_counter_increased(feed.get_all_time_counter, before)
        assert feed.get_all_time_counter() > before

    @allure.title("Счётчик «Выполнено за сегодня» увеличивается после нового заказа")
    def test_today_counter_increases(self, logged_in_driver, user):
        feed = FeedPage(logged_in_driver)
        feed.open(FEED_URL)
        before = feed.get_today_counter()
        api.create_order(user["token"])
        feed.wait_counter_increased(feed.get_today_counter, before)
        assert feed.get_today_counter() > before

    @allure.title("Номер оформленного заказа появляется в разделе «В работе»")
    def test_order_number_in_work(self, logged_in_driver, user):
        feed = FeedPage(logged_in_driver)
        feed.open(FEED_URL)
        order_number = api.create_order(user["token"])
        expected = str(order_number).lstrip("0")
        WebDriverWait(logged_in_driver, WAIT_ORDER_IN_WORK).until(
            lambda d: expected in feed.work_list_numbers()
        )
        assert expected in feed.work_list_numbers(), \
            f"Номер заказа {order_number} не появился в разделе «В работе»"
