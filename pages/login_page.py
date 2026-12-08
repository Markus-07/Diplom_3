import allure
from pages.base_page import BasePage


class Locators:
    # Разметка стенда: поле Email имеет type='text' и name='name',
    # поле Пароль — name='Пароль' (кириллицей), метка — отдельный <label>.
    EMAIL_INPUTS = (
        ("xpath", "//input[@type='text' and @name='name']"),
        ("xpath", "//label[text()='Email']/following-sibling::input"),
        ("xpath", "//input[@name='email']"),
        ("xpath", "//input[@type='email']"),
    )
    PASSWORD_INPUTS = (
        ("xpath", "//input[@type='password']"),
        ("xpath", "//input[@name='Пароль']"),
        ("xpath", "//label[text()='Пароль']/following-sibling::input"),
    )
    LOGIN_BUTTON = ("xpath", "//button[contains(text(), 'Войти')]")


class LoginPage(BasePage):
    @allure.step("Войти с email {email}")
    def login(self, email, password):
        self.first_present(Locators.EMAIL_INPUTS).send_keys(email)
        self.first_present(Locators.PASSWORD_INPUTS).send_keys(password)
        self.click(Locators.LOGIN_BUTTON)
