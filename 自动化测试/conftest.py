import pytest
from playwright.sync_api import Page


@pytest.fixture(scope="session")
def base_url():
    return "http://localhost:8080/aqi-monitor"


@pytest.fixture(scope="function")
def logged_in_page(page: Page, base_url: str) -> Page:
    """每个用例执行前自动登录，返回已登录的 page 对象。含重试机制。"""
    page.goto(f"{base_url}/LoginServlet", timeout=30000)
    page.fill('input[placeholder="请输入用户名"]', "admin")
    page.fill('input[placeholder="请输入密码"]', "admin123")
    page.click('button:has-text("登录")')
    # 等待跳转首页，最多等 30s（嵌入式 Tomcat 偶有延迟）
    try:
        page.wait_for_url("**/index.jsp", timeout=30000)
    except Exception:
        # 重试一次
        page.goto(f"{base_url}/LoginServlet", timeout=30000)
        page.fill('input[placeholder="请输入用户名"]', "admin")
        page.fill('input[placeholder="请输入密码"]', "admin123")
        page.click('button:has-text("登录")')
        page.wait_for_url("**/index.jsp", timeout=30000)
    return page


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """用例失败时自动截图"""
    outcome = yield
    report = outcome.get_result()
    if report.when in ("call", "setup") and report.failed:
        page = item.funcargs.get("page")
        if page:
            import os
            os.makedirs("screenshots", exist_ok=True)
            # nodeid 含 ::[] 等 Windows 非法字符，只取用例名
            safe_name = item.name.replace("/", "_").replace("\\", "_")
            page.screenshot(
                path=f"screenshots/{safe_name}.png",
                full_page=True
            )
