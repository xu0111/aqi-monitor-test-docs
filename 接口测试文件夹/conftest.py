"""
conftest.py — pytest 共享配置 & Fixtures

这是 pytest 项目的"中央厨房"，所有测试文件都能直接使用这里定义的 fixture。
pytest 会自动加载它，不需要 import。

Fixture 一览：
  base_url          — API 根地址
  client            — 匿名 Session（跳过代理）
  auth_client       — 已登录 Session（管理员权限）
  check_json        — JSON 响应格式校验函数
  check_response    — 通用响应校验函数
  assert_time       — 响应时间断言函数
"""
import pytest
import requests


# ============================================================
# ① 最基础的 fixture：API 基地址
# ============================================================
@pytest.fixture(scope="session")
def base_url():
    """所有接口的根 URL。session 级别：整个测试只创建一次"""
    return "http://localhost:8080/aqi-monitor"


# ============================================================
# ② 匿名 Session（不需要登录的接口用）
# ============================================================
@pytest.fixture(scope="session")
def client(base_url):
    """
    创建一个跳过系统代理的 requests Session。
    """
    session = requests.Session()
    session.trust_env = False
    yield session
    session.close()


# ============================================================
# ③ 已登录的 Session（需要管理员权限的接口用）
# ============================================================
@pytest.fixture(scope="session")
def auth_client(base_url):
    """
    登录后的 session。只有 Admin 和 POST/PUT/DELETE 接口需要。
    """
    session = requests.Session()
    session.trust_env = False

    resp = session.post(
        f"{base_url}/LoginServlet",
        data={"username": "admin", "password": "admin123"},
        timeout=10,
    )
    assert resp.status_code in [200, 302], f"登录失败: {resp.status_code}"

    yield session
    session.close()


# ============================================================
# ④ 响应 JSON 格式校验
# ============================================================
@pytest.fixture(scope="session")
def check_json():
    """
    返回一个校验函数，用于验证统一响应格式 {success, data/message}。

    使用方式：
        ok = check_json(resp, 200, success=True)
        ok = check_json(resp, 400, success=False)
    """
    def _check(resp, expected_status=200, success=True):
        assert resp.status_code == expected_status, \
            f"状态码: 期望 {expected_status}, 实际 {resp.status_code}"
        body = resp.json()
        assert isinstance(body, dict), f"响应不是 JSON 对象"
        assert "success" in body, f"响应缺少 success 字段: {list(body.keys())}"
        assert body["success"] is success, \
            f"success: 期望 {success}, 实际 {body['success']}"
        if success:
            assert "data" in body, "成功响应缺少 data 字段"
            return body["data"]
        else:
            assert "message" in body or "code" in body, \
                "失败响应缺少 message 或 code"
            return body
    return _check


# ============================================================
# ⑤ 通用响应校验（可配置允许的状态码范围）
# ============================================================
@pytest.fixture(scope="session")
def check_response():
    """
    返回一个校验函数，允许状态码在指定范围内。

    使用方式：
        check_response(resp, [200, 201])        # 必须在列表内
        check_response(resp, [200, 400, 500])   # 宽松模式
    """
    def _check(resp, allowed_codes, label=""):
        assert resp.status_code in allowed_codes, \
            f"{label} 状态码异常: {resp.status_code}, 允许范围 {allowed_codes}"
        return resp
    return _check


# ============================================================
# ⑥ 响应时间断言
# ============================================================
@pytest.fixture(scope="session")
def assert_time():
    """
    断言响应时间不超过阈值。

    使用方式：
        assert_time(resp, max_seconds=3.0)
    """
    def _check(resp, max_seconds=3.0):
        elapsed = resp.elapsed.total_seconds()
        assert elapsed < max_seconds, \
            f"响应超时: {elapsed:.2f}s (阈值 {max_seconds}s)"
        return elapsed
    return _check


# ============================================================
# ⑦ 常用测试数据
# ============================================================
@pytest.fixture(scope="session")
def test_data():
    """
    返回测试中常用的固定数据。
    集中管理方便修改（比如换环境时只改这里）。
    """
    return {
        "valid_point_id": 1,
        "another_point_id": 2,
        "nonexistent_id": 99999,
        "valid_city": "武汉",
        "valid_device_id": 1,
        "valid_device_key": "SENSOR-001",
    }


# ============================================================
# ⑧ 动态获取有效监测点ID（数据被测试改乱后也能自适应）
# ============================================================
@pytest.fixture(scope="session")
def live_point_id(client, base_url):
    """从 /api/points 获取一个真实存在的监测点ID（自适应数据变化）"""
    try:
        r = client.get(f"{base_url}/api/points", timeout=5)
        if r.status_code == 200:
            data = r.json().get("data", [])
            if isinstance(data, list) and data:
                return data[0].get("id", 2)
    except Exception:
        pass
    return 2  # fallback: id=1可能被删，默认2


@pytest.fixture(scope="session")
def live_device_id(auth_client, base_url):
    """从 /api/devices 获取一个真实存在的设备ID（自适应数据变化）"""
    try:
        r = auth_client.get(f"{base_url}/api/devices", timeout=5)
        if r.status_code == 200:
            data = r.json().get("data", [])
            if isinstance(data, list) and data:
                return data[0].get("id", 2)
    except Exception:
        pass
    return 2  # fallback
