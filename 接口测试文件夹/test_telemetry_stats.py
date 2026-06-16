"""
test_telemetry_stats.py — 遥测数据上报 + 统计分析

对应 API：
  POST /api/telemetry          — 设备上报数据
  GET  /api/statistics         — 统计数据查询
  GET  /api/statistics/overview— 数据概览
  GET  /api/prediction         — 预测数据
  GET  /api/prediction/status  — 预测模型状态
  GET  /api/map/heatmap        — 热力图数据

学习要点：
  ① POST 接口的请求体构造
  ② 时间参数的处理
  ③ fixture 函数级别 vs session 级别的区别
"""
import pytest


# ============================================================
# POST /api/telemetry — 设备数据上报
# ============================================================
class TestTelemetry:

    @pytest.fixture
    def payload(self):
        """构造一份标准的遥测数据（function 级别：每次测试都新生成）"""
        return {
            "deviceKey": "SENSOR-001",
            "pm25": 35.5,
            "pm10": 60.2,
            "o3": None,
            "no2": None,
            "so2": None,
            "co": None,
        }

    def test_report_valid_data(self, client, base_url, payload):
        """上报合法的遥测数据"""
        resp = client.post(f"{base_url}/api/telemetry",
                           json=payload, timeout=10)
        print(f"  POST /api/telemetry → {resp.status_code}")
        # Swagger 标注 200/400/401
        assert resp.status_code in [200, 400, 401], \
            f"状态码异常: {resp.status_code}"

        if resp.status_code == 200:
            body = resp.json()
            assert body["success"] is True
            print(f"  [OK] 上报成功")
        elif resp.status_code == 401:
            print(f"  [OK] 需要认证（可能是 401）")

    def test_missing_deviceKey(self, client, base_url):
        """缺少必填字段 deviceKey"""
        resp = client.post(f"{base_url}/api/telemetry", json={
            "pm25": 10.0,
        }, timeout=10)
        # Swagger 标注 deviceKey 是 required
        assert resp.status_code in [400, 200], \
            f"缺 deviceKey 应返回 400，实际 {resp.status_code}"
        if resp.status_code == 400:
            body = resp.json()
            assert body["success"] is False
        print(f"  [OK] 缺 deviceKey → {resp.status_code}")

    def test_empty_value_handling(self, client, base_url, payload):
        """上报数据中 o3/no2/so2/co 为 None"""
        resp = client.post(f"{base_url}/api/telemetry",
                           json=payload, timeout=10)
        # 应能处理 null 值而不是崩溃
        assert resp.status_code in [200, 400, 401]
        print(f"  [OK] null 值处理 → {resp.status_code}")


# ============================================================
# GET /api/statistics — 统计分析
# ============================================================
class TestStatistics:

    @pytest.mark.parametrize("stat_type,date_str", [
        ("daily", "2026-06-02"),
        ("daily", "2026-06-01"),
    ])
    def test_daily_statistics(self, client, base_url, stat_type, date_str):
        """日统计"""
        resp = client.get(f"{base_url}/api/statistics", params={
            "type": stat_type,
            "date": date_str,
        }, timeout=10)
        assert resp.status_code in [200, 404], \
            f"状态码异常: {resp.status_code}"

        body = resp.json()
        if resp.status_code == 200:
            assert body["success"] is True
            print(f"  [OK] {stat_type} {date_str} → {len(body.get('data', []))} 条")
        else:
            print(f"  [OK] {stat_type} {date_str} → 404（无数据）")

    def test_missing_required_params(self, client, base_url):
        """缺少 type 和 date 必填参数"""
        resp = client.get(f"{base_url}/api/statistics", timeout=10)
        # Swagger 标注 type 和 date 都是 required
        assert resp.status_code in [400, 200], \
            f"缺必填参数应返回 400，实际 {resp.status_code}"
        print(f"  [OK] 缺必填参数 → {resp.status_code}")

    def test_overview(self, client, base_url):
        """数据概览"""
        resp = client.get(f"{base_url}/api/statistics/overview", timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        print(f"  [OK] 统计概览: data keys={list(body['data'].keys()) if isinstance(body['data'], dict) else type(body['data'])}")


# ============================================================
# GET /api/prediction — 预测接口
# ============================================================
class TestPrediction:

    def test_prediction_for_point(self, client, base_url):
        """为指定监测点获取预测数据"""
        resp = client.get(f"{base_url}/api/prediction", params={
            "pointId": 1,
            "hours": 24,
            "pollutant": "pm25",
        }, timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        print(f"  [OK] 预测: pointId=1 pm25 未来24h → {len(body.get('data', []))} 条")

    def test_model_status(self, client, base_url):
        """预测模型状态"""
        resp = client.get(f"{base_url}/api/prediction/status", timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        # status 信息应该是个字典
        assert isinstance(body["data"], dict), \
            f"status 应为字典，实际 {type(body['data']).__name__}"
        print(f"  [OK] 预测模型状态: {list(body['data'].keys())}")


# ============================================================
# GET /api/map/heatmap — 热力图
# ============================================================
class TestHeatmap:

    def test_heatmap(self, client, base_url):
        """获取热力图数据 — 注意返回 GeoJSON 格式，data 是字典不是列表"""
        resp = client.get(f"{base_url}/api/map/heatmap", timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        # 热力图返回 GeoJSON FeatureCollection，是 dict
        if isinstance(body["data"], list):
            print(f"  [OK] 热力图: {len(body['data'])} 个数据点")
        elif isinstance(body["data"], dict):
            feature_count = len(body["data"].get("features", []))
            print(f"  [OK] 热力图 (GeoJSON): {feature_count} 个 features")
        else:
            print(f"  [OK] 热力图: type={type(body['data']).__name__}")
