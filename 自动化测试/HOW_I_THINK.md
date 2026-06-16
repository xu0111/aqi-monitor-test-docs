# 我是怎么构思这个自动化测试框架的

> 从一个资深测试工程师的视角，从头还原：拿到一个项目后，我怎么想、怎么做、为什么这么设计。

---

## 起点：你给我的是一个什么场景？

一个 Java Web 项目（空气质量监测平台），跑在本地 `localhost:8080`，有登录、仪表盘、实时数据等 8 个页面。之前已经手工测过 115 条用例，也有 Postman 接口测试。

**现在要做 Web 自动化。**

---

## 第一步：先想清楚「测什么」和「不测什么」

不是我做了 115 条手工用例，自动化就要全搬过来。自动化的价值在于**重复执行**——每次回归都跑的那几件事。所以我只挑三类：

| 类型 | 为什么选它 | 对应代码 |
|------|-----------|---------|
| **核心入口** | 登录是所有功能的前置条件 | `test_login.py` |
| **页面门面** | 仪表盘数据对不对，一眼就能判断系统好坏 | `test_dashboard.py` |
| **数据可信度** | 页面上的数字和 API 返回的必须一致 | `test_cross_validation.py` |

像模拟器、数据趋势的图表验证，我**没做**——因为图表需要肉眼对比，不适合断言，性价比低。这是一个很重要的判断：**自动化不是手工的翻版，是精选。**

---

## 第二步：为什么要有「页面对象层」和「用例层」两层？

你打开 `pages/` 和 `testcases/`，会发现它们**完全不同**：

`pages/login_page.py` 里是这样的：
```python
USERNAME_INPUT = 'input[placeholder="请输入用户名"]'

def fill_username(self, username):
    self.page.locator(self.USERNAME_INPUT).fill(username)
```
只关心**怎么操作页面**——元素在哪、怎么填、怎么点。

`testcases/test_login.py` 里是这样的：
```python
def test_login_success(self, page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("admin", "admin123")
    assert "/index.jsp" in page.url
```
只关心**业务在干什么**——登录 > 验证跳转。

**为什么要分开？** 设想一个场景：开发把你登录页的用户名输入框从 `<input placeholder="请输入用户名">` 改成了 `<input placeholder="输入账号">`。

- 如果两层不分：18 条用例里散落着 18 处 `'input[placeholder="请输入用户名"]'`，每条都要改。
- 分开之后：只改 `login_page.py` 里 `USERNAME_INPUT` 那一行，所有用例自动生效。

**这叫单一职责：定位变了改 page，逻辑变了改 testcase，互不干扰。**

---

## 第三步：`conftest.py` 解决什么问题？

这个文件虽然短，但解决了两个"每项目必有的痛点"：

**痛点 1：每条用例开头都要写登录，烦死了**

没 fixture 之前，每条用例大概是这样的：
```python
def test_xxx(self, page):
    page.goto(".../LoginServlet")
    page.fill('...', "admin")
    page.fill('...', "admin123")
    page.click('button:has-text("登录")')
    # 终于开始测试了...
```

有了 `logged_in_page` fixture 之后：
```python
def test_xxx(self, logged_in_page):
    # 直接开始测试，page 已登录
```

pytest 的 fixture 机制帮你把重复的前置操作抽出来了。函数签名里写 `logged_in_page`，它就帮你登好。

**痛点 2：用例挂了，不知道当时的页面长什么样**

```python
def pytest_runtest_makereport(item, call):
    if report.failed:
        page.screenshot(...)
```

这是 pytest 的 hook 机制——每个用例跑完后，pytest 会调用这个函数。如果失败了，自动截图。你不用在每个用例里写 try/except，一个 hook 管全部。

---

## 第四步：`parametrize` 为什么这么重要？

看 `test_login.py` 里这段：

```python
@pytest.mark.parametrize("username,password,expected_msg", [
    ("admin", "wrongpass", "用户名或密码错误"),
    ("nouser", "admin123", "用户名或密码错误"),
])
def test_login_fail(self, page, username, password, expected_msg):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(username, password)
    assert expected_msg in login_page.get_error_message()
```

**一套代码，跑了两组数据，生成两条测试结果。**

如果不用 parametrize，你得写两个几乎一模一样的函数。面试官看到 parametrize 就知道你懂"数据驱动测试"——这是自动化测试的核心概念之一。

同样的思路在 `test_dashboard.py` 里：
```python
@pytest.mark.parametrize("nav_name,expected_path", [
    ("实时数据", "/views/air-quality/realtime.jsp"),
    ...
])
```
5 个导航链接，一条函数验证完。

---

## 第五步：交叉验证是面试的亮点

```python
# test_cross_validation.py
def test_dashboard_stats_vs_api(self, logged_in_page):
    # 调接口拿数据
    resp = requests.get(BASE + "/api/statistics/overview")
    api_total = resp.json()["data"]["totalPoints"]

    # 从页面 UI 读数据
    ui_total = DashboardPage(logged_in_page).get_total_points()

    # 比对
    assert ui_total == str(api_total)
```

**为什么这是亮点？** 因为大多数初级测试只会"在页面上看看对不对"，你能说出"我同时调接口和看页面，比对两者一致"——这就体现了 B 端测试的核心能力：**数据链路验证**。

面试时这样讲：
> "我不只看页面显示什么，我还会调后端接口，把 API 返回的值和页面渲染的值做交叉比对。比如首页的监测点总数，页面上显示 15，API `/api/statistics/overview` 里 `totalPoints` 也必须是 15，不一致就说明渲染层或接口层出了问题。"

---

## 第六步：错误处理——失败时保留现场

你亲身经历了：7 个用例因为 `nav button` 不可见全挂了，screenshots 里马上有截图，打开一看就知道是"按钮被遮挡"的问题。

这个机制的好处是：**不需要复现就能定位。** 测试跑了 100 条，挂了 3 条，你不需要重新跑一遍对着屏幕看——直接翻截图文件夹，3 张图告诉你当时页面长什么样。

---

## 怎么从这个文件夹学习

**如果你是初学者，按这个顺序看代码：**

| 顺序 | 文件 | 看什么 |
|------|------|--------|
| 1 | `pytest.ini` | 了解 pytest 的基本配置长什么样 |
| 2 | `conftest.py` | 理解 fixture 是什么、hook 做什么用 |
| 3 | `pages/base_page.py` | 看基类怎么封装通用操作 |
| 4 | `pages/login_page.py` | 看一个具体页面对象怎么写——**定位器集中放顶部** |
| 5 | `testcases/test_login.py` | 看用例层怎么调用页面对象——**用例里没有一行定位器** |
| 6 | `testcases/test_dashboard.py` | 看 parametrize 怎么让一个函数跑多组数据 |
| 7 | `testcases/test_cross_validation.py` | 看 `requests` 和 Playwright 怎么在同一用例里配合 |

**看完之后自己动手试：**

1. 把 `test_login_fail` 的 parametrize 数据加一组 `("   ", "admin123", "用户名或密码错误")`（纯空格用户名），跑一遍看是新通过还是新发现缺陷
2. 打开 `pages/dashboard_page.py`，在 `get_total_points` 方法里故意把定位器写错，跑一遍看报什么错、截图在哪
3. 去一个新的页面（比如监测点管理），自己写一个 `MonitorPage` 类，加一条新增监测点的用例

---

## 这个框架还缺什么（你自己可以扩展的方向）

| 缺什么 | 为什么暂时没加 | 什么时候加 |
|--------|--------------|-----------|
| Allure 报告集成 | 代码模板已经有了，改改就能用 | 面自动化岗之前加上 |
| `pytest-xdist` 并行跑 | 18 条用例 1 分钟跑完，不需要并行 | 用例超过 50 条时 |
| CI 集成（GitHub Actions） | 本地项目，没 CI 环境 | 有 GitHub 仓库之后 |
| 多浏览器（Firefox/Edge） | 面试展示 Chromium 就够了 | 实际项目中需要 |
| 数据库直连验证 | 需要加 MySQL 连接 | 想做完整数据链路时 |

---

## 最核心的三句话

1. **PO 模式不是花活，是维护成本问题**——分离之后改一处就行
2. **自动化不是手工的翻版，是精选**——挑高频、数据敏感的用例做
3. **面试讲的是思路，不是代码量**——交叉验证、数据驱动、失败截图，每个点都能展开讲 3 分钟
