# demo_selenium.py — Selenium 最小可运行示例
# ChromeDriver 已手动下载到 C:\Users\15964\Desktop\测试\chromedriver\

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service

# 1. 使用本地 ChromeDriver 启动浏览器
service = Service(r"C:\Users\15964\Desktop\测试\chromedriver\chromedriver-win64\chromedriver.exe")
driver = webdriver.Chrome(service=service)

# 2. 打开登录页面
driver.get("http://localhost:8080/aqi-monitor/LoginServlet")

# 3. 找到元素并操作
driver.find_element(By.CSS_SELECTOR, 'input[placeholder="请输入用户名"]').send_keys("admin")
driver.find_element(By.CSS_SELECTOR, 'input[placeholder="请输入密码"]').send_keys("admin123")
# Selenium 的 CSS 选择器不支持 :has-text()，用 XPath 按文字找按钮
driver.find_element(By.XPATH, '//button[contains(text(),"登录")]').click()

# 4. 验证结果
assert "index" in driver.current_url
print("登录成功！当前URL:", driver.current_url)

# 5. 关闭浏览器
driver.quit()
