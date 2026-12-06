from pages.base_page import BasePage


class Locators:
    # Поля входа: пробуем атрибуты, затем метки полей и позицию в форме
    EMAIL_INPUTS = (
        ("xpath", "//input[@name='email']"),
        ("xpath", "//input[@type='email']"),
        ("xpath", "//label[contains(., 'Email')]//input"),
        ("xpath", "//form//input[1]"),
    )
    PASSWORD_INPUTS = (
        ("xpath", "//input[@name='password']"),
        ("xpath", "//input[@type='password']"),
        ("xpath", "//label[contains(., 'Пароль')]//input"),
        ("xpath", "//form//input[2]"),
    )
    LOGIN_BUTTON = ("xpath", "//button[contains(text(), 'Войти')]")


class LoginPage(BasePage):
    def _first_present(self, variants, timeout=None):
        last_error = None
        for locator in variants:
            try:
                return self.find(locator, timeout)
            except Exception as e:
                last_error = e
        raise last_error

    def login(self, email, password):
        self._first_present(Locators.EMAIL_INPUTS).send_keys(email)
        self._first_present(Locators.PASSWORD_INPUTS).send_keys(password)
        self.click(Locators.LOGIN_BUTTON)
