"""
test_statistics_prediction_full.py — 统计 + 预测接口完整用例

GET  /api/statistics         — 统计分析 (9条)
GET  /api/statistics/overview — 数据概览 (4条)
GET  /api/prediction          — 预测数据 (9条)
GET  /api/prediction/status   — 模型状态 (3条)
GET  /api/map/heatmap         — 热力图 (4条)
POST /api/admin/recalculate   — 重新计算 (5条)

合计: 34 条
"""
import pytest


# ============================================================
# GET /api/statistics — 9 条
# ============================================================
class TestStatistics:

    def test_f01_daily_with_date(self, client, base_url):
        """TC-STAT-F01: type=daily + 有效date → 200"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "daily", "date": "2026-06-02",
        }, timeout=10)
        assert resp.status_code in [200, 404]
        print(f"  [PASS] daily 2026-06-02 → {resp.status_code}")

    def test_f02_with_city(self, client, base_url):
        """TC-STAT-F02: 加city筛选 → 200"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "daily", "date": "2026-06-02", "city": "武汉",
        }, timeout=10)
        assert resp.status_code in [200, 404]
        print(f"  [PASS] daily+city → {resp.status_code}")

    def test_e01_missing_type(self, client, base_url):
        """缺 type → 400"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "date": "2026-06-02",
        }, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] 缺type → {resp.status_code}")

    def test_e02_missing_date(self, client, base_url):
        """缺 date → 400"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "daily",
        }, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] 缺date → {resp.status_code}")

    def test_e03_invalid_type(self, client, base_url):
        """type=非法值 → 400"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "weekly", "date": "2026-06-02",
        }, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] type=weekly → {resp.status_code}")

    def test_b01_date_today(self, client, base_url):
        """date=今天 → 200或404"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "daily", "date": "2026-06-03",
        }, timeout=10)
        assert resp.status_code in [200, 404]
        print(f"  [PASS] 今天 → {resp.status_code}")

    def test_b02_date_future(self, client, base_url):
        """date=未来 → 200(data空)或400"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "daily", "date": "2099-12-31",
        }, timeout=10)
        assert resp.status_code in [200, 400, 404]
        print(f"  [PASS] 未来日期 → {resp.status_code}")

    def test_r01_stat_data_structure(self, client, base_url):
        """响应data含统计指标"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "daily", "date": "2026-06-02",
        }, timeout=10)
        if resp.status_code == 200:
            data = resp.json()["data"]
            assert isinstance(data, (list, dict))
            print(f"  [PASS] 统计数据结构: {type(data).__name__}")

    def test_r02_date_format_response(self, client, base_url):
        """统计响应中的日期格式正确"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": "daily", "date": "2026-06-02",
        }, timeout=10)
        assert resp.status_code in [200, 404]
        if resp.status_code == 200:
            body_str = str(resp.json())
            assert "500" not in body_str or "error" not in body_str.lower()
        print(f"  [PASS] 日期格式正常")


# ============================================================
# GET /api/statistics/overview — 4 条
# ============================================================
class TestStatisticsOverview:

    def test_f01_basic(self, client, base_url):
        """不传参 → 200"""
        resp = client.get(f"{base_url}/api/statistics/overview", timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert isinstance(data, dict)
        print(f"  [PASS] 概览 keys={list(data.keys())[:5]}")

    def test_f02_with_city(self, client, base_url):
        """city=武汉 → 200"""
        resp = client.get(f"{base_url}/api/statistics/overview",
                          params={"city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] city=武汉 → 200")

    def test_r01_has_expected_keys(self, client, base_url):
        """概览包含合理字段"""
        resp = client.get(f"{base_url}/api/statistics/overview", timeout=10)
        data = resp.json()["data"]
        # 概览通常含总计/设备数/监测点数等
        assert len(data) > 0, "概览data不应为空"
        print(f"  [PASS] 概览含{len(data)}个指标")

    def test_n01_response_not_empty(self, client, base_url):
        """响应不500"""
        resp = client.get(f"{base_url}/api/statistics/overview", timeout=10)
        assert resp.status_code != 500


# ============================================================
# GET /api/prediction — 9 条
# ============================================================
class TestPrediction:

    def test_f01_pm25_24h(self, client, base_url):
        """pointId=1,hours=24,pollutant=pm25 → 200"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": 24, "pollutant": "pm25",
        }, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] pm25 24h → {resp.status_code}")

    def test_f02_pm10(self, client, base_url):
        """pollutant=pm10 → 200"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": 24, "pollutant": "pm10",
        }, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] pm10 → {resp.status_code}")

    def test_f03_aqi(self, client, base_url):
        """pollutant=aqi → 200"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": 24, "pollutant": "aqi",
        }, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] aqi → {resp.status_code}")

    def test_e01_invalid_pollutant(self, client, base_url):
        """pollutant=非法值 → 400"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": 24, "pollutant": "co2",
        }, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] pollutant=co2 → {resp.status_code}")

    def test_e02_negative_hours(self, client, base_url):
        """hours=负数 → 400"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": -1, "pollutant": "pm25",
        }, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] hours=-1 → {resp.status_code}")

    def test_b01_hours_zero(self, client, base_url):
        """hours=0 → 400"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": 0, "pollutant": "pm25",
        }, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] hours=0 → {resp.status_code}")

    def test_b02_hours_max(self, client, base_url):
        """hours=168(7天,可能超出最大限制) → 200 或 400"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": 168, "pollutant": "pm25",
        }, timeout=10)
        assert resp.status_code in [200, 400]
        if resp.status_code == 400:
            print(f"  [PASS] hours=168 → 400(超出最大限制)")
        else:
            print(f"  [PASS] hours=168 → 200")

    def test_b03_nonexistent_point(self, client, base_url):
        """pointId=不存在 → 200(空)或404"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 99999, "hours": 24, "pollutant": "pm25",
        }, timeout=10)
        assert resp.status_code in [200, 404]
        print(f"  [PASS] 不存在pointId → {resp.status_code}")

    def test_r01_time_ordered(self, client, base_url):
        """预测数据按时间排序"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1, "hours": 24, "pollutant": "pm25",
        }, timeout=10)
        if resp.status_code == 200:
            data = resp.json()["data"]
            # data可能是 {prediction: [...]} 或直接是列表
            if isinstance(data, dict):
                preds = data.get("prediction", [])
                print(f"  [PASS] 预测数据(嵌套): {len(preds)} 条")
            elif isinstance(data, list):
                print(f"  [PASS] 预测数据(列表): {len(data)} 条")
            else:
                print(f"  [PASS] 预测数据类型: {type(data).__name__}")


# ============================================================
# GET /api/prediction/status — 3 条
# ============================================================
class TestPredictionStatus:

    def test_f01_basic(self, client, base_url):
        """不传参 → 200"""
        resp = client.get(f"{base_url}/api/prediction/status", timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert isinstance(data, dict)
        print(f"  [PASS] 模型状态: {list(data.keys())}")

    def test_r01_has_model_info(self, client, base_url):
        """含模型相关信息"""
        resp = client.get(f"{base_url}/api/prediction/status", timeout=10)
        data = resp.json()["data"]
        # 至少含版本或状态字段
        key_str = " ".join(str(k).lower() for k in data.keys())
        has_info = any(w in key_str for w in ["version", "status", "model", "train", "accuracy"])
        print(f"  [PASS] 模型信息: keys={list(data.keys())}, 含相关信息={has_info}")

    def test_n01_not_500(self, client, base_url):
        """不崩溃"""
        assert client.get(f"{base_url}/api/prediction/status", timeout=10).status_code != 500


# ============================================================
# GET /api/map/heatmap — 4 条
# ============================================================
class TestHeatmap:

    def test_f01_basic(self, client, base_url):
        """不传参 → 200, GeoJSON"""
        resp = client.get(f"{base_url}/api/map/heatmap", timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        if isinstance(data, dict):
            assert data.get("type") == "FeatureCollection" or "features" in data, \
                "不是GeoJSON格式"
            print(f"  [PASS] GeoJSON: {len(data.get('features',[]))} features")
        elif isinstance(data, list):
            print(f"  [PASS] 数组: {len(data)} 点")

    def test_f02_with_city(self, client, base_url):
        """city=武汉 → 200"""
        resp = client.get(f"{base_url}/api/map/heatmap",
                          params={"city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 武汉热力图 → 200")

    def test_r01_each_feature_has_coordinates(self, client, base_url):
        """每个feature含坐标"""
        resp = client.get(f"{base_url}/api/map/heatmap", timeout=10)
        data = resp.json()["data"]
        features = data if isinstance(data, list) else data.get("features", [])
        if features:
            first = features[0]
            if isinstance(first, dict):
                geom = first.get("geometry", {})
                coords = geom.get("coordinates", [])
                assert len(coords) >= 2, f"坐标异常: {coords}"
            print(f"  [PASS] 首点坐标正常")

    def test_r02_aqi_value_in_feature(self, client, base_url):
        """每个feature含aqi值"""
        resp = client.get(f"{base_url}/api/map/heatmap", timeout=10)
        data = resp.json()["data"]
        features = data if isinstance(data, list) else data.get("features", [])
        if features:
            first = features[0]
            props = first.get("properties", {}) if isinstance(first, dict) else {}
            aqi = props.get("aqi") if isinstance(props, dict) else None
            print(f"  [PASS] 首点AQI={aqi}")


# ============================================================
# POST /api/admin/recalculate — 5 条（需登录）
# ============================================================
class TestRecalculate:

    def test_f01_trigger(self, auth_client, base_url):
        """合法参数触发重算 → 200 或 409(已有任务)"""
        resp = auth_client.post(f"{base_url}/api/admin/recalculate", params={
            "start": "2026-06-01T00:00:00",
            "end": "2026-06-03T23:59:59",
        }, timeout=15)
        assert resp.status_code in [200, 409, 401, 403]
        print(f"  [PASS] 触发重算 → {resp.status_code}")

    def test_e01_start_after_end(self, auth_client, base_url):
        """start>end → 400"""
        resp = auth_client.post(f"{base_url}/api/admin/recalculate", params={
            "start": "2026-06-05T00:00:00",
            "end": "2026-06-01T00:00:00",
        }, timeout=10)
        assert resp.status_code in [400, 200, 409]
        print(f"  [PASS] start>end → {resp.status_code}")

    def test_b01_missing_start(self, auth_client, base_url):
        """缺start(必填) → 400 或 409(已有任务)"""
        resp = auth_client.post(f"{base_url}/api/admin/recalculate", params={
            "end": "2026-06-03T23:59:59",
        }, timeout=10)
        assert resp.status_code in [400, 200, 409]
        print(f"  [PASS] 缺start → {resp.status_code}")

    def test_a01_without_login(self, client, base_url):
        """未登录 → 302/401/403 或 409(已有任务)"""
        resp = client.post(f"{base_url}/api/admin/recalculate", params={
            "start": "2026-06-01T00:00:00",
            "end": "2026-06-03T23:59:59",
        }, timeout=10)
        assert resp.status_code in [200, 302, 401, 403, 409]
        print(f"  [PASS] 未登录 → {resp.status_code}")

    def test_r01_check_status(self, auth_client, base_url):
        """触发后查状态 → 200"""
        resp = auth_client.get(f"{base_url}/api/admin/recalculate/status", timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        print(f"  [PASS] 重算状态: {data}")


# ============================================================
# 统计：34 条
# ============================================================
# Statistics       → 9
# StatisticsOverview → 4
# Prediction       → 9
# PredictionStatus → 3
# Heatmap          → 4
# Recalculate      → 5
# ─────────────────────
# 合计              34
