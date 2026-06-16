# demo02_dashboard.py — Selenium 进阶练习：仪表盘验证 + 导航切换
# 前提：WSL2 中已启动被测系统 (bash run-embedded.sh)

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ============================================================
# 1. 启动浏览器 + 登录
# ============================================================
service = Service(r"C:\Users\15964\Desktop\测试\chromedriver\chromedriver-win64\chromedriver.exe")
driver = webdriver.Chrome(service=service)
wait = WebDriverWait(driver, 10)  # 全局显式等待，最多等10秒

driver.get("http://localhost:8080/aqi-monitor/LoginServlet")
driver.find_element(By.CSS_SELECTOR, 'input[placeholder="请输入用户名"]').send_keys("admin")
driver.find_element(By.CSS_SELECTOR, 'input[placeholder="请输入密码"]').send_keys("admin123")
driver.find_element(By.XPATH, '//button[contains(text(),"登录")]').click()

# 等待登录成功跳转
wait.until(EC.url_contains("index.jsp"))
print("[OK] 登录成功，当前URL:", driver.current_url)

# ============================================================
# 2. 验证首页统计卡片数据
# ============================================================
print("\n--- 验证统计卡片 ---")

# 页面结构：4张卡片，每张 h6 是标签名，h2 是数值
# 定位方式：通过 h6 的文本找到卡片容器，再取 h2 的值
cards = {
    "监测点总数": None,
    "真实设备": None,
    "今日平均AQI": None,
    "预警数量": None,
}

for label in cards:
    # XPath: 找到文字为 label 的 h6，往上找父容器，再往下找 h2
    xpath = f'//h6[contains(text(),"{label}")]/ancestor::div[contains(@class,"card")]//h2'
    try:
        value_el = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
        cards[label] = value_el.text
        print(f"  {label}: {cards[label]}")
    except:
        print(f"  {label}: [未找到]")

# 断言：卡片数值不能为空
for label, value in cards.items():
    assert value is not None and value != "", f"FAIL: {label} 数值为空"
    print(f"  [PASS] {label} 数据正常")

# ============================================================
# 3. 验证导航菜单
# ============================================================
print("\n--- 验证导航菜单 ---")

nav_items = ["首页", "实时数据", "数据趋势", "监测点管理", "数据管理", "模拟器"]

for nav_name in nav_items:
    # 用多种 XPath 策略尝试定位导航链接（不同页面结构适配）
    strategies = [
        f'//a[contains(@class,"nav-link") and contains(text(),"{nav_name}")]',
        f'//ul[contains(@class,"navbar-nav")]//a[contains(text(),"{nav_name}")]',
        f'//div[contains(@class,"sidebar")]//a[contains(text(),"{nav_name}")]',
        f'//a[contains(@href,"jsp") and contains(text(),"{nav_name}")]',
    ]
    found = False
    for xpath in strategies:
        try:
            link = driver.find_element(By.XPATH, xpath)
            link.click()
            time.sleep(0.5)
            print(f"  [PASS] 导航到「{nav_name}」- {driver.current_url.split('/')[-1]}")
            found = True
            break
        except:
            continue

    if not found:
        # 兜底：打印页面所有链接文字帮助定位
        all_links = driver.find_elements(By.XPATH, '//a')
        link_texts = [l.text.strip() for l in all_links if l.text.strip()]
        print(f"  [FAIL] 导航「{nav_name}」未找到。页面链接: {link_texts[:10]}")

# 回到首页：用任意包含"首页"的可点击链接
for xpath in [
    '//a[contains(@class,"nav-link") and contains(text(),"首页")]',
    '//a[contains(text(),"首页")]',
]:
    try:
        driver.find_element(By.XPATH, xpath).click()
        break
    except:
        continue
time.sleep(0.5)

# ============================================================
# 4. 验证退出登录
# ============================================================
print("\n--- 验证退出登录 ---")
# 退出链接可能在导航栏或页面任意位置
for xpath in [
    '//a[contains(@class,"nav-link") and contains(text(),"退出")]',
    '//a[contains(text(),"退出")]',
]:
    try:
        driver.find_element(By.XPATH, xpath).click()
        break
    except:
        continue
wait.until(EC.url_contains("LoginServlet"))
print("[OK] 退出成功，回到登录页:", driver.current_url)

# ============================================================
# 5. 验证未登录拦截（安全测试）
# ============================================================
print("\n--- 验证未登录拦截 ---")
driver.get("http://localhost:8080/aqi-monitor/index.jsp")
time.sleep(1)
# 未登录直接访问首页应被重定向
if "LoginServlet" in driver.current_url:
    print("[PASS] 未登录访问首页，已被重定向到登录页")
else:
    print("[FAIL] 未登录直接访问了首页，存在安全漏洞！")

# ============================================================
# 6. 截图保存
# ============================================================
driver.save_screenshot(r"C:\Users\15964\Desktop\测试\空气质量监测平台_测试文档\selenium\screenshot_end.png")
print("\n[OK] 截图已保存")

# ============================================================
# 7. 关闭浏览器
# ============================================================
driver.quit()
print("[OK] 浏览器已关闭，测试完成")
