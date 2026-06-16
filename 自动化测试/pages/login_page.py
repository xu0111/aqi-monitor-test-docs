import allure
from playwright.sync_api import Page
from pages.base_page import BasePage


class LoginPage(BasePage):
    """登录页 — /LoginServlet"""

    # 元素定位（集中管理，改一处全改）
    USERNAME_INPUT = 'input[placeholder="请输入用户名"]'
    PASSWORD_INPUT = 'input[placeholder="请输入密码"]'
    LOGIN_BUTTON = 'button:has-text("登录")'
    ERROR_MSG = '[role="alert"]'

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = "/LoginServlet"

    def open(self):
        self.navigate(self.url)
        self.wait_for_load()

    def fill_username(self, username: str):
        self.page.locator(self.USERNAME_INPUT).fill(username)

    def fill_password(self, password: str):
        self.page.locator(self.PASSWORD_INPUT).fill(password)

    def click_login(self):
        self.page.locator(self.LOGIN_BUTTON).click()

    def login(self, username: str, password: str):
        with allure.step(f"登录：用户名={username}"):
            self.fill_username(username)
            self.fill_password(password)
            self.click_login()

    def get_error_message(self) -> str | None:
        locator = self.page.locator(self.ERROR_MSG)
        if locator.is_visible(timeout=3000):
            return locator.inner_text()
        return None

    def is_on_login_page(self) -> bool:
        return "/LoginServlet" in self.page.url
