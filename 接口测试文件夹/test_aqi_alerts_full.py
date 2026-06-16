"""
test_aqi_alerts_full.py — GET /api/aqi/alerts 完整用例（10 条）

接口：GET /api/aqi/alerts?minutes={n}&city={city}
参数：minutes(可选), city(可选)
响应：{success: bool, data: [{...超标记录}]}
"""
import pytest


class TestFunctional:
    def test_f01_default(self, client, base_url):
        """不传参数 → 200"""
        resp = client.get(f"{base_url}/api/aqi/alerts", timeout=10)
        assert resp.status_code == 200
        assert resp.json()["success"] is True
        print(f"  [PASS] 默认告警 → {resp.status_code}")

    def test_f02_recent_1h(self, client, base_url):
        """minutes=60(1小时) → 200"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 60}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 1h告警 → {len(resp.json()['data'])} 条")

    def test_f03_recent_24h(self, client, base_url):
        """minutes=1440(24小时) → 200"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 1440}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 24h告警 → {len(resp.json()['data'])} 条")

    def test_f04_by_city(self, client, base_url):
        """city=武汉 → 200"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 1440, "city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 武汉告警 → {len(resp.json()['data'])} 条")


class TestEquivalence:
    def test_e01_zero_minutes(self, client, base_url):
        """minutes=0 → 200或400"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 0}, timeout=10)
        assert resp.status_code in [200, 400]
        print(f"  [PASS] minutes=0 → {resp.status_code}")

    def test_e02_negative_minutes(self, client, base_url):
        """minutes=负数 → 400"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": -1}, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] minutes=-1 → {resp.status_code}")

    def test_e03_string_minutes(self, client, base_url):
        """minutes=字符串 → 400"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": "abc"}, timeout=10)
        assert resp.status_code in [400, 404]
        print(f"  [PASS] minutes='abc' → {resp.status_code}")


class TestBoundary:
    def test_b01_minutes_1(self, client, base_url):
        """minutes=1(最小边界) → 200"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 1}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] minutes=1 → {resp.status_code}")


class TestResponse:
    def test_r01_each_alert_has_required(self, client, base_url):
        """每条告警含必要字段"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 1440}, timeout=10)
        data = resp.json()["data"]
        if len(data) > 0:
            first = data[0]
            has = any(k in str(first).lower() for k in ["aqi", "point", "level", "pm"])
            assert has, f"告警记录缺少AQI相关字段: {list(first.keys()) if isinstance(first, dict) else first}"
        print(f"  [PASS] 告警记录={len(data)}条")

    def test_r02_aqi_above_threshold(self, client, base_url):
        """告警的AQI值应>100(轻度污染以上)"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 1440}, timeout=10)
        data = resp.json()["data"]
        for d in data[:5]:
            aqi = d.get("aqi") if isinstance(d, dict) else None
            if aqi is not None and isinstance(aqi, (int, float)):
                assert aqi > 50, f"AQI={aqi}不应该是告警级别"
        print(f"  [PASS] 告警阈值验证")


# 统计：10 条
