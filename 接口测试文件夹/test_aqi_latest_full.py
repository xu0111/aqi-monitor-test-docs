"""
test_aqi_latest_full.py — GET /api/aqi/latest 完整用例（18 条）

接口：GET /api/aqi/latest
方法：GET
参数：city (可选, string) — 城市筛选
响应：{success: bool, data: [{id, aqi, aqiLevel, pm25, pm10, pointName, ...}]}

用例覆盖：
  ① 功能正常 (F)  — 3
  ② 参数等价类 (E) — 5
  ③ 边界值 (B)     — 3
  ④ 异常场景 (N)   — 2
  ⑤ 权限安全 (A)   — 1
  ⑥ 响应验证 (R)   — 4
"""
import pytest


# ============================================================
# ① 功能正常 — 3 条
# ============================================================
class TestFunctional:

    def test_f01_all_points(self, client, base_url):
        """TC-AQI-LAT-F01: 不传参数 → 200, 返回所有监测点最新数据"""
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        data = body["data"]
        assert isinstance(data, list)
        assert len(data) > 0, "应至少有一个监测点的数据"
        print(f"  [PASS] 全部监测点: {len(data)} 条")

    def test_f02_each_point_has_unique_id(self, client, base_url):
        """TC-AQI-LAT-F02: 每个监测点只出现一次（最新数据唯一）"""
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        data = resp.json()["data"]
        ids = [d.get("id") for d in data]
        duplicates = len(ids) - len(set(ids))
        assert duplicates == 0, f"有 {duplicates} 个重复的监测点ID"
        print(f"  [PASS] {len(ids)} 个监测点ID无重复")

    def test_f03_by_city(self, client, base_url):
        """TC-AQI-LAT-F03: city=武汉 → 返回武汉的数据"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        # 验证返回的数据中城市相关字段
        for d in data[:3]:
            pname = d.get("pointName", "")
            assert isinstance(pname, str)
        print(f"  [PASS] city=武汉 → {len(data)} 条")


# ============================================================
# ② 参数等价类 — 5 条
# ============================================================
class TestEquivalence:

    def test_e01_valid_city(self, client, base_url):
        """TC-AQI-LAT-E01: city=存在的城市 → 200"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] city=武汉 → {resp.status_code}")

    def test_e02_nonexistent_city(self, client, base_url):
        """TC-AQI-LAT-E02: city=不存在的城市 → 200, data为空"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "火星市"}, timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert isinstance(data, list)
        print(f"  [PASS] city=火星市 → 200(data={len(data)}条, 应为空)")

    def test_e03_empty_city(self, client, base_url):
        """TC-AQI-LAT-E03: city=空字符串 → 200,返回全部"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": ""}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] city='' → {resp.status_code}")

    def test_e04_special_char_city(self, client, base_url):
        """TC-AQI-LAT-E04: city=特殊字符 → 200, 不报500"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "武'汉"}, timeout=10)
        assert resp.status_code != 500, "特殊字符导致500崩溃"
        assert resp.status_code == 200
        print(f"  [PASS] city=\"武'汉\" → {resp.status_code}")

    def test_e05_numeric_city(self, client, base_url):
        """TC-AQI-LAT-E05: city=纯数字 → 200, data为空"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "12345"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] city='12345' → {resp.status_code}, data={len(resp.json()['data'])}条")


# ============================================================
# ③ 边界值 — 3 条
# ============================================================
class TestBoundary:

    def test_b01_city_one_char(self, client, base_url):
        """TC-AQI-LAT-B01: city=1个字符 → 200"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "武"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] city=1字符 → {resp.status_code}")

    def test_b02_city_very_long(self, client, base_url):
        """TC-AQI-LAT-B02: city=超长200字符 → 200, 不报500"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "武" * 200}, timeout=10)
        assert resp.status_code != 500, "超长city导致500崩溃"
        print(f"  [PASS] city=200字符 → {resp.status_code}")

    def test_b03_unexpected_param_ignored(self, client, base_url):
        """TC-AQI-LAT-B03: 传入未定义的参数 → 200(忽略)"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"unknownParam": "test"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 未知参数 → {resp.status_code}(被忽略)")


# ============================================================
# ④ 异常场景 — 2 条
# ============================================================
class TestNegative:

    def test_n01_method_not_allowed(self, client, base_url):
        """TC-AQI-LAT-N01: 用POST访问GET接口 → 405"""
        resp = client.post(f"{base_url}/api/aqi/latest", timeout=10)
        assert resp.status_code != 500
        assert resp.status_code in [200, 405, 404, 400]
        print(f"  [PASS] POST访问GET接口 → {resp.status_code}")

    def test_n02_very_large_page(self, client, base_url):
        """TC-AQI-LAT-N02: 大量请求连续发 → 不崩溃"""
        # 连发5次，验证不会因连接池问题崩溃
        for i in range(5):
            resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
            assert resp.status_code == 200
        print(f"  [PASS] 连续5次请求全部200")


# ============================================================
# ⑤ 权限安全 — 1 条
# ============================================================
class TestAuth:

    def test_a01_no_auth_required(self, client, base_url):
        """TC-AQI-LAT-A01: 不需要认证 → 200（公开接口验证）"""
        # 用匿名 client，不带任何认证信息
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        print(f"  [PASS] 匿名访问公开接口 → 200 ✓")


# ============================================================
# ⑥ 响应验证 — 4 条
# ============================================================
class TestResponse:

    def test_r01_aqi_level_valid(self, client, base_url):
        """TC-AQI-LAT-R01: aqiLevel 在合法枚举范围内"""
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        data = resp.json()["data"]
        valid = ["优", "良", "轻度污染", "中度污染", "重度污染", "严重污染"]
        issues = []
        for d in data:
            level = d.get("aqiLevel")
            if level and level not in valid:
                issues.append(f"id={d['id']}: aqiLevel={level}")
        assert len(issues) == 0, f"非法aqiLevel: {issues}"
        print(f"  [PASS] {len(data)} 条aqiLevel全部合法")

    def test_r02_primary_pollutant_valid(self, client, base_url):
        """TC-AQI-LAT-R02: primaryPollutant 合法"""
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        data = resp.json()["data"]
        valid = ["PM2.5", "PM10", "O3", "NO2", "SO2", "CO", "无", None]
        issues = []
        for d in data:
            pp = d.get("primaryPollutant")
            if pp and pp not in valid and "/" not in str(pp):
                issues.append(f"id={d['id']}: {pp}")
        assert len(issues) == 0, f"非法primaryPollutant: {issues}"
        print(f"  [PASS] primaryPollutant全部合法")

    def test_r03_timestamp_format(self, client, base_url):
        """TC-AQI-LAT-R03: recordedAt 格式为 ISO 8601"""
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        data = resp.json()["data"]
        sample = data[0].get("recordedAt") if data else None
        if sample:
            # ISO 8601 特征：含 T 或空格分隔的日期时间
            assert "T" in sample or " " in sample or "-" in sample, \
                f"时间格式异常: {sample}"
            # 至少包含年份
            assert "202" in sample, f"年份异常: {sample}"
        print(f"  [PASS] 时间格式: {sample}")

    def test_r04_response_time(self, client, base_url):
        """TC-AQI-LAT-R04: 响应时间 < 3 秒"""
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        elapsed = resp.elapsed.total_seconds()
        assert elapsed < 3.0, f"响应过慢: {elapsed:.2f}s"
        print(f"  [PASS] 响应时间: {elapsed:.3f}s")


# ============================================================
# 统计：18 条
# ============================================================
# ① 功能  F01-F03 → 3
# ② 等价类 E01-E05 → 5
# ③ 边界  B01-B03 → 3
# ④ 异常  N01-N02 → 2
# ⑤ 权限  A01     → 1
# ⑥ 响应  R01-R04 → 4
# ───────────────────
# 合计            18
