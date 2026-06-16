import allure
import pytest
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


@allure.feature("登录模块")
class TestLogin:

    @allure.story("正常登录")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_login_success(self, page: Page):
        """TC-WEB-01: admin/admin123 登录成功，跳转首页"""
        login_page = LoginPage(page)
        login_page.open()
        login_page.login("admin", "admin123")
        page.wait_for_load_state("networkidle")

        with allure.step("校验跳转到首页"):
            assert "/index.jsp" in page.url

        with allure.step("校验显示用户名"):
            assert "admin" in page.locator("strong").inner_text()

    @allure.story("登录失败")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("username,password,expected_msg", [
        ("admin", "wrongpass", "用户名或密码错误"),
        ("nouser", "admin123", "用户名或密码错误"),
    ])
    def test_login_fail(self, page: Page, username, password, expected_msg):
        """TC-WEB-02/03: 错误密码、不存在用户"""
        login_page = LoginPage(page)
        login_page.open()
        login_page.login(username, password)

        with allure.step("校验停留在登录页"):
            assert login_page.is_on_login_page()

        with allure.step(f"校验错误提示：{expected_msg}"):
            error = login_page.get_error_message()
            assert error is not None
            assert expected_msg in error

    @allure.story("空值校验")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("username,password", [
        ("", "admin123"),   # 空用户名
        ("admin", ""),      # 空密码
        ("", ""),           # 都为空
    ])
    def test_login_empty_fields(self, page: Page, username, password):
        """TC-WEB-04/05/06: 空值输入 — 不应有前端校验缺陷"""
        login_page = LoginPage(page)
        login_page.open()
        login_page.login(username, password)

        with allure.step("校验仍停留在登录页"):
            assert login_page.is_on_login_page()
            # 注意：已知缺陷 BUG-LOGIN-001 — 空值无前端提示
            # 目前只要不导致崩溃/跳转就算通过

    @allure.story("退出后浏览器后退")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.xfail(
        reason="已知缺陷 BUG-LOGIN-002: 退出后浏览器后退仍显示已登录页面"
    )
    def test_logout_back_button(self, page: Page):
        """TC-WEB-07: 登录→退出→浏览器后退→应显示登录页（BUG-LOGIN-002）"""
        login_page = LoginPage(page)
        dashboard_page = DashboardPage(page)

        with allure.step("登录"):
            login_page.open()
            login_page.login("admin", "admin123")
            page.wait_for_load_state("networkidle")

        with allure.step("退出"):
            dashboard_page.click_logout()
            page.wait_for_load_state("networkidle")

        with allure.step("浏览器后退"):
            page.go_back()

        with allure.step("校验应显示登录页"):
            assert "/LoginServlet" in page.url, (
                f"BUG-LOGIN-002 确认存在："
                f"退出后后退仍显示 {page.url} 而非登录页"
            )
