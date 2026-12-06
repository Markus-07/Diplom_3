"""Диагностика стенда Stellar Burgers.

Запусти:  python probe.py
и пришли вывод в чат — по нему точно поправим локаторы.
"""
import time
from selenium import webdriver

BASE_URL = "https://stellarburgers.education-services.ru"

driver = webdriver.Chrome()
driver.maximize_window()


def dump(url, name):
    driver.get(url)
    time.sleep(5)
    print("=" * 15, name, "=" * 15)
    print("URL после загрузки:", driver.current_url)
    print("Поля ввода (input):")
    for i in driver.find_elements("tag name", "input"):
        print("   type=%r name=%r placeholder=%r visible=%s" % (
            i.get_attribute("type"), i.get_attribute("name"),
            i.get_attribute("placeholder"), i.is_displayed()))
    print("Модальные окна/оверлеи:")
    for m in driver.find_elements(
            "xpath",
            "//*[contains(@class,'Modal') or contains(@class,'overlay')]"):
        print("   class=%r displayed=%s" % (
            m.get_attribute("class"), m.is_displayed()))


dump(BASE_URL, "ГЛАВНАЯ")
dump(BASE_URL + "/login", "ВХОД")
dump(BASE_URL + "/feed", "ЛЕНТА ЗАКАЗОВ")

try:
    el = driver.find_element(
        "xpath", "//p[contains(text(), 'Конструктор')]")
    el.click()
    time.sleep(3)
    print("Клик по «Конструктор» из ленты: URL =", driver.current_url)
except Exception as e:
    print("Клик по «Конструктор» упал:",
          type(e).__name__, str(e)[:300])

driver.quit()
