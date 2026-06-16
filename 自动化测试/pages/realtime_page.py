import allure
from playwright.sync_api import Page
from pages.base_page import BasePage


class RealtimePage(BasePage):
    """实时数据页 — /views/air-quality/realtime.jsp"""

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = "/views/air-quality/realtime.jsp"

    def open(self):
        self.navigate(self.url)
        self.wait_for_load()

    def get_card_count(self) -> int:
        cards = self.page.locator("[class*='card']")
        return cards.count()

    def get_card_names(self) -> list[str]:
        headings = self.page.locator("h6")
        return headings.all_inner_texts()

    def get_card_aqi_by_name(self, name: str) -> str | None:
        card = self.page.locator("h6", has_text=name).locator(".. >> ..")
        aqi_text = card.locator("h2, [class*='aqi']").first.inner_text()
        return aqi_text

    def get_last_update_time(self) -> str:
        return self.page.locator("text=最后更新").inner_text()

    def click_card_by_name(self, name: str):
        with allure.step(f"点击监测点卡片：{name}"):
            card = self.page.locator(f'[class*="card"]:has-text("{name}")')
            card.click()

    def get_first_card_name(self) -> str:
        return self.page.locator("h6").first.inner_text()
