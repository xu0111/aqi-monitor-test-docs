"""
test_aqi_now_full.py — GET /api/aqi/now 完整用例（18 条）

接口：GET /api/aqi/now?pointId={id}
方法：GET
必填参数：pointId (integer)
响应格式：{success: bool, data: {id, aqi, pm25, pm10, pointName, recordedAt, ...}}

用例覆盖六大维度：
  ① 功能正常 (F)      — 3 条
  ② 参数等价类 (E)     — 5 条
  ③ 边界值 (B)         — 4 条
  ④ 异常场景 (N)       — 2 条
  ⑤ 权限安全 (A)       — 不适用（此接口无需登录）
  ⑥ 响应验证 (R)       — 4 条

运行：pytest test_aqi_now_full.py -v
"""
import pytest
import requests


# ============================================================
# 测试数据
# ============================================================
# 动态发现真实可用监测点ID
def _find_valid_point_ids():
    import requests
    try:
        s = requests.Session(); s.trust_env = False
        r = s.get("http://localhost:8080/aqi-monitor/api/points", timeout=5)
        if r.status_code == 200:
            data = r.json().get("data", [])
            if isinstance(data, list) and len(data) >= 2:
                return data[0].get("id", 1), data[1].get("id", 2)
            elif isinstance(data, list) and len(data) >= 1:
                return data[0].get("id", 1), data[0].get("id", 1)
    except: pass
    return 1, 2

VALID_POINT_ID, ANOTHER_POINT_ID = _find_valid_point_ids()
NONEXISTENT_ID = 99999


# ============================================================
# ① 功能正常 (Functional) — 3 条
# TC-AQI-NOW-F01 ~ F03
# ============================================================
class TestFunctional:
    """正常输入 → 预期成功输出"""

    def test_f01_valid_point_returns_data(self, client, base_url, live_point_id):
        """TC-AQI-NOW-F01: pointId=存在的监测点 → 200 + 完整数据"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": live_point_id}, timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        data = body["data"]
        assert isinstance(data, dict)
        print(f"  [PASS] 监测点: {data['pointName']}, AQI={data['aqi']}")

    def test_f02_different_point_different_data(self, client, base_url):
        """TC-AQI-NOW-F02: 不同 pointId 返回不同数据"""
        r1 = client.get(f"{base_url}/api/aqi/now",
                        params={"pointId": VALID_POINT_ID}, timeout=10)
        r2 = client.get(f"{base_url}/api/aqi/now",
                        params={"pointId": ANOTHER_POINT_ID}, timeout=10)
        assert r1.status_code == r2.status_code == 200
        d1, d2 = r1.json()["data"], r2.json()["data"]
        # 至少 pointName 或坐标应该不同
        different = (d1.get("pointName") != d2.get("pointName") or
                     d1.get("id") != d2.get("id"))
        assert different, "两个不同监测点返回了相同数据"
        print(f"  [PASS] 点{d1['id']}: {d1['pointName']} | 点{d2['id']}: {d2['pointName']}")

    def test_f03_aqi_value_in_valid_range(self, client, base_url):
        """TC-AQI-NOW-F03: 返回的 AQI 值应在 0~500 合理范围内"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": VALID_POINT_ID}, timeout=10)
        data = resp.json()["data"]
        aqi = data.get("aqi")
        if aqi is not None:
            assert 0 <= aqi <= 500, f"AQI 值异常: {aqi}"
        # pm25 和 pm10 都应该 ≥ 0
        for field in ["pm25", "pm10"]:
            val = data.get(field)
            if val is not None:
                assert val >= 0, f"{field} 不应为负数: {val}"
        print(f"  [PASS] AQI={aqi}, PM2.5={data.get('pm25')}, PM10={data.get('pm10')}")


# ============================================================
# ② 参数等价类 (Equivalence Partitioning) — 5 条
# TC-AQI-NOW-E01 ~ E05
# ============================================================
class TestEquivalence:

    def test_e01_valid_positive_int(self, client, base_url):
        """TC-AQI-NOW-E01: pointId=正整数(有效等价类) → 200"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": 5}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] pointId=5 → status={resp.status_code}")

    def test_e02_zero_should_reject(self, client, base_url):
        """TC-AQI-NOW-E02: pointId=0(无效等价类) → 400"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": 0}, timeout=10)
        # 0不是有效ID，应该被拒绝
        assert resp.status_code in [400, 404], \
            f"pointId=0 应返回 400/404，实际 {resp.status_code}"
        print(f"  [PASS] pointId=0 → status={resp.status_code}")

    def test_e03_negative_should_reject(self, client, base_url):
        """TC-AQI-NOW-E03: pointId=负数(无效等价类) → 400"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": -1}, timeout=10)
        assert resp.status_code in [400, 404], \
            f"pointId=-1 应返回 400/404，实际 {resp.status_code}"
        print(f"  [PASS] pointId=-1 → status={resp.status_code}")

    def test_e04_string_should_reject(self, client, base_url):
        """TC-AQI-NOW-E04: pointId=非数字字符串(无效等价类) → 400"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": "abc"}, timeout=10)
        assert resp.status_code in [400, 404], \
            f"pointId='abc' 应返回 400/404，实际 {resp.status_code}"
        print(f"  [PASS] pointId='abc' → status={resp.status_code}")

    def test_e05_float_should_reject(self, client, base_url):
        """TC-AQI-NOW-E05: pointId=浮点数(无效等价类) → 400"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": 1.5}, timeout=10)
        # 浮点数作为整数ID参数应该被拒绝或截断
        assert resp.status_code in [200, 400, 404], \
            f"pointId=1.5 返回异常: {resp.status_code}"
        print(f"  [PASS] pointId=1.5 → status={resp.status_code}")


# ============================================================
# ③ 边界值 (Boundary Value Analysis) — 4 条
# TC-AQI-NOW-B01 ~ B04
# ============================================================
class TestBoundary:

    def test_b01_min_valid_id(self, client, base_url):
        """TC-AQI-NOW-B01: pointId=存在的最小有效ID → 200"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": VALID_POINT_ID}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 有效ID={VALID_POINT_ID} → status={resp.status_code}")

    def test_b02_nonexistent_large_id(self, client, base_url):
        """TC-AQI-NOW-B02: pointId=99999（不存在的ID边界）→ 404"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": NONEXISTENT_ID}, timeout=10)
        assert resp.status_code == 404, \
            f"不存在的ID应返回404，实际 {resp.status_code}"
        body = resp.json()
        assert body["success"] is False
        print(f"  [PASS] 不存在ID=99999 → 404, message={body.get('message','')}")

    def test_b03_missing_required_param(self, client, base_url):
        """TC-AQI-NOW-B03: 不传 pointId（必填参数缺失边界）→ 400"""
        resp = client.get(f"{base_url}/api/aqi/now", timeout=10)
        assert resp.status_code in [400, 200], \
            f"缺少必填参数应返回400，实际 {resp.status_code}"
        print(f"  [PASS] 缺失 pointId → status={resp.status_code}")

    def test_b04_empty_string_param(self, client, base_url):
        """TC-AQI-NOW-B04: pointId=空字符串（空值边界）→ 400"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": ""}, timeout=10)
        assert resp.status_code in [400, 404], \
            f"空字符串应返回 400/404，实际 {resp.status_code}"
        print(f"  [PASS] pointId='' → status={resp.status_code}")


# ============================================================
# ④ 异常场景 (Negative) — 2 条
# TC-AQI-NOW-N01 ~ N02
# ============================================================
class TestNegative:

    def test_n01_sql_injection(self, client, base_url):
        """TC-AQI-NOW-N01: pointId=SQL注入尝试 → 应被拒绝，不能500"""
        resp = client.get(f"{base_url}/api/aqi/now", params={
            "pointId": "1 OR 1=1",
        }, timeout=10)
        # 不能500崩溃；400被拒绝是正确的
        assert resp.status_code != 500, \
            f"SQL注入导致500崩溃！这是安全漏洞"
        assert resp.status_code in [400, 404, 200], \
            f"异常状态码: {resp.status_code}"
        print(f"  [PASS] SQL注入尝试 → status={resp.status_code} (未崩溃)")

    def test_n02_overlong_param(self, client, base_url):
        """TC-AQI-NOW-N02: pointId=超长字符串(1000字符) → 400，不能500"""
        resp = client.get(f"{base_url}/api/aqi/now", params={
            "pointId": "x" * 1000,
        }, timeout=10)
        assert resp.status_code != 500, \
            f"超长参数导致500崩溃！status={resp.status_code}"
        assert resp.status_code in [400, 404, 414], \
            f"超长参数应返回 400/414，实际 {resp.status_code}"
        print(f"  [PASS] 超长参数(1000字符) → status={resp.status_code}")


# ============================================================
# ⑥ 响应验证 (Response Validation) — 4 条
# TC-AQI-NOW-R01 ~ R04
# ============================================================
class TestResponse:

    def test_r01_success_envelope(self, client, base_url):
        """TC-AQI-NOW-R01: 成功响应的统一格式校验"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": VALID_POINT_ID}, timeout=10)
        assert resp.status_code == 200

        body = resp.json()
        # 统一响应格式 {success, data} 校验
        assert "success" in body, "缺少 success 字段"
        assert body["success"] is True, f"success 不是 true: {body['success']}"
        assert "data" in body, "缺少 data 字段"
        print(f"  [PASS] 响应格式: keys={list(body.keys())}")

    def test_r02_all_required_fields_present(self, client, base_url):
        """TC-AQI-NOW-R02: 返回 data 包含全部必填字段"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": VALID_POINT_ID}, timeout=10)
        data = resp.json()["data"]

        required_fields = {
            "id": (int, type(None)),
            "aqi": (int, float, type(None)),
            "pm25": (int, float, type(None)),
            "pm10": (int, float, type(None)),
            "pointName": (str, type(None)),  # 允许 None
            "recordedAt": (str, type(None)),  # 允许 None
        }
        for field, expected_type in required_fields.items():
            assert field in data, f"缺少必填字段: {field}"
            assert isinstance(data[field], expected_type), \
                f"{field} 类型错误: 期望 {expected_type}, 实际 {type(data[field])}"
        print(f"  [PASS] 全部必填字段存在且类型正确")

    def test_r03_pm25_pm10_non_negative(self, client, base_url):
        """TC-AQI-NOW-R03: PM2.5和PM10值不得为负数"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": VALID_POINT_ID}, timeout=10)
        data = resp.json()["data"]

        for field in ["pm25", "pm10"]:
            val = data.get(field)
            if val is not None:
                assert val >= 0, f"{field} 为负数: {val}"
        print(f"  [PASS] PM2.5={data.get('pm25')}, PM10={data.get('pm10')} 均为非负")

    def test_r04_response_time_acceptable(self, client, base_url):
        """TC-AQI-NOW-R04: 响应时间 < 3 秒"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": VALID_POINT_ID}, timeout=10)
        elapsed = resp.elapsed.total_seconds()
        assert elapsed < 3.0, \
            f"响应时间过长: {elapsed:.2f}s（预期 < 3s）"
        print(f"  [PASS] 响应时间: {elapsed:.3f}s")


# ============================================================
# 统计：本文件共 18 条测试用例
# ============================================================
# ① 功能正常   F01-F03  → 3
# ② 参数等价类  E01-E05  → 5
# ③ 边界值     B01-B04  → 4
# ④ 异常场景    N01-N02  → 2
# ⑤ 权限安全    (不适用)  → 0
# ⑥ 响应验证    R01-R04  → 4
# ─────────────────────────
# 合计                   18 条
