from playwright.sync_api import Page, expect
import allure


class BasePage:
    """所有页面对象的基类，封装通用操作"""

    def __init__(self, page: Page):
        self.page = page
        self.base_url = "http://localhost:8080/aqi-monitor"

    def navigate(self, path: str = ""):
        with allure.step(f"导航到 {self.base_url}{path}"):
            self.page.goto(f"{self.base_url}{path}")

    def wait_for_load(self):
        self.page.wait_for_load_state("networkidle")

    def get_text(self, locator: str):
        return self.page.locator(locator).inner_text()

    def take_screenshot(self, name: str):
        self.page.screenshot(path=f"screenshots/{name}.png", full_page=True)
