import allure
from playwright.sync_api import Page
from pages.base_page import BasePage


class DashboardPage(BasePage):
    """首页仪表盘 — /index.jsp"""

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = "/index.jsp"

    # 导航链接（侧边栏）
    NAV_LINKS = {
        "首页": "首页",
        "实时数据": "实时数据",
        "数据趋势": "数据趋势",
        "监测点管理": "监测点管理",
        "数据管理": "数据管理",
        "模拟器": "模拟器",
    }

    def open(self):
        self.navigate(self.url)
        self.wait_for_load()

    def get_stat_value(self, label: str) -> str:
        with allure.step(f"获取统计卡片值：{label}"):
            card = self.page.locator("h6", has_text=label).locator("..")
            return card.locator("h2").inner_text()

    def get_total_points(self) -> str:
        return self.get_stat_value("监测点总数")

    def get_real_devices(self) -> str:
        return self.get_stat_value("真实设备")

    def get_today_avg_aqi(self) -> str:
        return self.get_stat_value("今日平均AQI")

    def get_alert_count(self) -> str:
        return self.get_stat_value("预警数量")

    def get_ranking_count(self) -> int:
        items = self.page.locator(
            "text=监测点 AQI 排名 ~ generic >> nth=3 >> generic"
        ).count()
        return max(0, items)

    def get_username_display(self) -> str:
        return self.page.locator("strong").inner_text()

    def click_nav(self, name: str):
        with allure.step(f"点击导航：{name}"):
            # 限定在侧边栏 #navbarNav 内，避免页面快捷链接干扰
            self.page.locator("#navbarNav").get_by_role("link", name=name, exact=True).click()

    def click_logout(self):
        with allure.step("点击退出"):
            self.page.get_by_role("link", name="退出").click()

    def is_on_page(self) -> bool:
        return "/index.jsp" in self.page.url
