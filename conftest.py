import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
import api
from data import LOGIN_URL
from pages.login_page import LoginPage

# HEADLESS=1 — тесты идут без окон браузера, заметно быстрее
HEADLESS = os.environ.get("HEADLESS", "0") == "1"


@pytest.fixture(params=["chrome", "firefox"], ids=["chrome", "firefox"])
def driver(request):
    if request.param == "chrome":
        options = ChromeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        driver = webdriver.Chrome(options=options)
    else:
        options = FirefoxOptions()
        if HEADLESS:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
    driver.set_window_size(1920, 1080)
    yield driver
    driver.quit()


@pytest.fixture
def user():
    user_data = api.register_user()
    yield user_data
    api.delete_user(user_data["token"])


@pytest.fixture
def logged_in_driver(driver, user):
    page = LoginPage(driver)
    page.open(LOGIN_URL)
    page.login(user["email"], user["password"])
    return driver
