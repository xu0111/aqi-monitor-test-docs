import allure
import pytest
from playwright.sync_api import Page
from pages.dashboard_page import DashboardPage


@allure.feature("首页仪表盘")
class TestDashboard:

    @allure.story("页面加载")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_dashboard_loads(self, logged_in_page: Page):
        """TC-WEB-08: 登录后首页正常加载 — 四张统计卡片均有数值"""
        page = logged_in_page
        dashboard = DashboardPage(page)

        with allure.step("校验监测点总数"):
            assert dashboard.get_total_points() == "15"

        with allure.step("校验今日平均AQI"):
            aqi = dashboard.get_today_avg_aqi()
            assert aqi.isdigit(), f"今日平均AQI应为数字，实际：{aqi}"

        with allure.step("校验预警数量"):
            assert dashboard.get_alert_count() == "0"

    @allure.story("导航跳转")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("nav_name,expected_path", [
        ("实时数据", "/views/air-quality/realtime.jsp"),
        ("数据趋势", "/views/air-quality/trend-forecast.jsp"),
        ("监测点管理", "/views/points/list.jsp"),
        ("数据管理", "/views/data/management.jsp"),
        ("模拟器", "/views/simulator/index.jsp"),
    ])
    def test_navigation(self, logged_in_page: Page, nav_name, expected_path):
        """TC-WEB-09~13: 侧边栏各导航链接可正常跳转"""
        page = logged_in_page
        dashboard = DashboardPage(page)

        # 桌面视口侧边栏始终可见，直接点击导航链接
        dashboard.click_nav(nav_name)
        page.wait_for_load_state("networkidle")

        with allure.step(f"校验URL包含 {expected_path}"):
            assert expected_path in page.url

    @allure.story("退出登录")
    @allure.severity(allure.severity_level.NORMAL)
    def test_logout(self, logged_in_page: Page):
        """TC-WEB-14: 点击退出回到登录页"""
        page = logged_in_page
        dashboard = DashboardPage(page)

        dashboard.click_logout()
        page.wait_for_load_state("networkidle")

        with allure.step("校验回到登录页"):
            assert "/LoginServlet" in page.url
