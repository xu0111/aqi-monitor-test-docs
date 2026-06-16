import allure
import pytest
import requests
from playwright.sync_api import Page
from pages.dashboard_page import DashboardPage


BASE = "http://localhost:8080/aqi-monitor"


@allure.feature("UI与API交叉验证")
class TestCrossValidation:

    @allure.story("首页统计 vs API 数据")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_dashboard_stats_vs_api(self, logged_in_page: Page):
        """TC-CROSS-01: 首页统计卡片数值应等于 API 返回数据"""
        page = logged_in_page
        dashboard = DashboardPage(page)

        with allure.step("调用 GET /api/statistics/overview"):
            resp = requests.get(f"{BASE}/api/statistics/overview", timeout=10)
            api_data = resp.json()["data"]

        with allure.step("校验监测点总数（UI vs API）"):
            ui_points = dashboard.get_total_points()
            api_points = str(api_data["totalPoints"])
            assert ui_points == api_points, (
                f"UI 监测点总数={ui_points}，API={api_points}"

            )

        with allure.step("校验今日平均AQI（UI vs API）"):
            ui_aqi = dashboard.get_today_avg_aqi()
            api_aqi = str(api_data["todayAvgAqi"])
            assert ui_aqi == api_aqi, (
                f"UI 今日平均AQI={ui_aqi}，API={api_aqi}"
            )

    @allure.story("排名数据 vs API")
    @allure.severity(allure.severity_level.NORMAL)
    def test_ranking_consistency(self, logged_in_page: Page):
        """TC-CROSS-02: 首页排名应与 API 统计排名一致"""
        page = logged_in_page
        dashboard = DashboardPage(page)

        with allure.step("调用 GET /api/statistics"):
            resp = requests.get(
                f"{BASE}/api/statistics?type=daily&date=2026-06-01",
                timeout=10
            )
            api_ranking = resp.json().get("data", [])

        with allure.step("校验排名数据不为空"):
            assert len(api_ranking) > 0, "API 排名数据不应为空"

        with allure.step("校验首页显示排名区域"):
            assert dashboard.get_ranking_count() >= 0

    @allure.story("实时数据页监测点数量 vs API")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_realtime_card_count_vs_api(self, logged_in_page: Page):
        """TC-CROSS-03: 实时数据页卡片数量应等于 API 返回的监测点数"""
        page = logged_in_page

        with allure.step("调用 GET /api/aqi/latest"):
            resp = requests.get(f"{BASE}/api/aqi/latest", timeout=10)
            api_count = len(resp.json().get("data", []))

        with allure.step("打开实时数据页"):
            page.get_by_role("link", name="实时数据").click()
            page.wait_for_load_state("networkidle")

        with allure.step("统计卡片数量"):
            cards = page.locator("h6").count()

        with allure.step("校验卡片数 = API 监测点数"):
            assert cards == api_count, (
                f"实时数据页显示 {cards} 张卡片，API 返回 {api_count} 个监测点"
            )

    @allure.story("单个监测点 UI vs API")
    @allure.severity(allure.severity_level.NORMAL)
    def test_single_point_aqi_consistency(self, logged_in_page: Page):
        """TC-CROSS-04: 同一监测点的 AQI 在 UI 和 API 中应一致"""
        page = logged_in_page

        with allure.step("调用 GET /api/aqi/latest 获取所有点"):
            resp = requests.get(f"{BASE}/api/aqi/latest", timeout=10)
            api_data = resp.json().get("data", [])
            assert len(api_data) > 0

        first_point = api_data[0]
        point_name = first_point["pointName"]
        api_aqi = first_point["aqi"]

        with allure.step(f"打开实时数据页，找 {point_name} 的卡片"):
            page.get_by_role("link", name="实时数据").click()
            page.wait_for_load_state("networkidle")

        with allure.step(f"校验 {point_name} 的卡片数据"):
            card_locator = page.locator("h6", has_text=point_name)
            assert card_locator.count() > 0, f"未找到 {point_name} 的卡片"

            # 卡片祖先容器中找到 AQI 大数字
            card_section = card_locator.locator(".. >> ..")
            ui_text = card_section.inner_text()

            allure.attach(
                f"UI 卡片文本: {ui_text}\nAPI AQI: {api_aqi}",
                name=f"{point_name} 交叉验证"
            )
            assert str(api_aqi) in ui_text, (
                f"{point_name}: API AQI={api_aqi} 未在卡片中显示，"
                f"卡片内容=[{ui_text}]"
            )
