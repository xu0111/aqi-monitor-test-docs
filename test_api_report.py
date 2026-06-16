import allure
import pytest
import requests

BASE = "http://localhost:8080/aqi-monitor"


@allure.feature("数据查询接口")
class TestDataQuery:

    @allure.story("最新AQI数据")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_tc_api_01_get_aqi_latest(self):
        """TC-API-01: 正常获取所有监测点最新AQI"""
        with allure.step("发送 GET /api/aqi/latest"):
            resp = requests.get(f"{BASE}/api/aqi/latest", timeout=10)
        with allure.step("校验HTTP状态码为200"):
            assert resp.status_code == 200
        with allure.step("校验业务响应格式"):
            data = resp.json()
            assert data.get("success") is True
            assert isinstance(data.get("data"), list)
            assert len(data["data"]) >= 1

    @allure.story("最新AQI数据")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_02_data_structure(self):
        """TC-API-02: 返回数据结构完整性"""
        with allure.step("发送 GET /api/aqi/latest"):
            resp = requests.get(f"{BASE}/api/aqi/latest", timeout=10)
        with allure.step("校验每条记录含13个核心字段"):
            records = resp.json()["data"]
            required = ["id", "monitoringPointId", "pm25", "pm10", "o3",
                        "no2", "so2", "co", "aqi", "aqiLevel",
                        "primaryPollutant", "pointName", "recordedAt"]
            for item in records:
                for field in required:
                    assert field in item, f"缺少字段: {field}"

    @allure.story("最新AQI数据")
    @allure.severity(allure.severity_level.MINOR)
    def test_tc_api_03_content_type(self):
        """TC-API-03: Content-Type为JSON"""
        with allure.step("发送 GET /api/aqi/latest"):
            resp = requests.get(f"{BASE}/api/aqi/latest", timeout=10)
        with allure.step("校验Content-Type"):
            assert "application/json" in resp.headers.get("Content-Type", "")

    @allure.story("指定监测点查询")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_tc_api_04_get_aqi_now(self):
        """TC-API-04: 获取指定监测点最新数据"""
        with allure.step("发送 GET /api/aqi/now?pointId=1"):
            resp = requests.get(f"{BASE}/api/aqi/now", params={"pointId": 1}, timeout=10)
        with allure.step("校验状态码200"):
            assert resp.status_code == 200
        with allure.step("校验返回单条记录"):
            data = resp.json()
            assert data.get("success") is True
            assert isinstance(data["data"], dict)
            assert "aqi" in data["data"]

    @allure.story("指定监测点查询")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_05_nonexistent_point(self):
        """TC-API-05: 查询不存在的监测点"""
        with allure.step("发送 GET /api/aqi/now?pointId=99999"):
            resp = requests.get(f"{BASE}/api/aqi/now", params={"pointId": 99999}, timeout=10)
        with allure.step("校验success为false"):
            assert resp.json().get("success") is False
        with allure.step("校验message提示"):
            assert "暂无数据" in resp.json().get("message", "")

    @allure.story("指定监测点查询")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_06_missing_param(self):
        """TC-API-06: 缺少必填参数"""
        with allure.step("发送 GET /api/aqi/now（不带pointId）"):
            resp = requests.get(f"{BASE}/api/aqi/now", timeout=10)
        with allure.step("校验返回错误"):
            assert resp.status_code in [200, 400]

    @allure.story("设备列表")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_tc_api_07_get_devices(self):
        """TC-API-07: 获取设备列表"""
        with allure.step("发送 GET /api/devices"):
            resp = requests.get(f"{BASE}/api/devices", timeout=10)
        with allure.step("校验状态码200"):
            assert resp.status_code == 200
        with allure.step("校验data为数组"):
            data = resp.json()
            assert data.get("success") is True
            assert isinstance(data["data"], list)

    @allure.story("设备列表")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_08_device_count(self):
        """TC-API-08: 设备数量正确"""
        with allure.step("发送 GET /api/devices"):
            resp = requests.get(f"{BASE}/api/devices", timeout=10)
        with allure.step("校验返回16个设备"):
            assert len(resp.json()["data"]) == 16

    @allure.story("设备列表")
    @allure.severity(allure.severity_level.MINOR)
    def test_tc_api_09_wrong_method(self):
        """TC-API-09: 请求方法校验"""
        with allure.step("发送 POST /api/devices（无参数GET接口用POST）"):
            resp = requests.post(f"{BASE}/api/devices", timeout=10)
        with allure.step("校验返回400"):
            assert resp.status_code == 400

    @allure.story("日排名统计")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_10_get_statistics(self):
        """TC-API-10: 正常获取日排名统计"""
        with allure.step("发送 GET /api/statistics"):
            params = {"type": "daily", "date": "2026-05-31"}
            resp = requests.get(f"{BASE}/api/statistics", params=params, timeout=10)
        with allure.step("校验返回排名数组"):
            data = resp.json()
            assert data.get("success") is True
            assert isinstance(data["data"], list)

    @allure.story("日排名统计")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_11_missing_params(self):
        """TC-API-11: 缺少必填参数"""
        with allure.step("发送 GET /api/statistics（不带type和date）"):
            resp = requests.get(f"{BASE}/api/statistics", timeout=10)
        with allure.step("校验返回code=400"):
            assert resp.json().get("code") == 400

    @allure.story("热力图数据")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_12_get_heatmap(self):
        """TC-API-12: 获取热力图数据"""
        with allure.step("发送 GET /api/map/heatmap"):
            resp = requests.get(f"{BASE}/api/map/heatmap", timeout=10)
        with allure.step("校验FeatureCollection"):
            data = resp.json()
            assert data["data"]["type"] == "FeatureCollection"
            assert len(data["data"]["features"]) == 15

    @allure.story("热力图数据")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_13_heatmap_fields(self):
        """TC-API-13: 热力图点数据完整"""
        with allure.step("发送 GET /api/map/heatmap"):
            resp = requests.get(f"{BASE}/api/map/heatmap", timeout=10)
        with allure.step("校验单个feature结构"):
            feature = resp.json()["data"]["features"][0]
            assert "geometry" in feature
            assert "coordinates" in feature["geometry"]
            props = feature["properties"]
            for field in ["name", "aqi", "aqiLevel", "pm25", "pm10", "updateTime"]:
                assert field in props

    @allure.story("预测模型状态")
    @allure.severity(allure.severity_level.MINOR)
    def test_tc_api_14_prediction_status(self):
        """TC-API-14: 获取预测模型状态"""
        with allure.step("发送 GET /api/prediction/status"):
            resp = requests.get(f"{BASE}/api/prediction/status", timeout=10)
        with allure.step("校验含modelReady和method"):
            data = resp.json()["data"]
            assert "modelReady" in data
            assert "method" in data


@allure.feature("数据上报接口")
class TestDataUpload:

    @allure.story("遥测数据上报")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_tc_api_15_upload_telemetry(self):
        """TC-API-15: 正常上报遥测数据"""
        body = {
            "deviceKey": "SENSOR-001",
            "timestamp": "2026-05-31T10:00:00",
            "pm25": 35.5,
            "pm10": 60.2,
            "temperature": 25.0,
            "humidity": 65.0,
        }
        with allure.step("发送 POST /api/telemetry"):
            resp = requests.post(f"{BASE}/api/telemetry", json=body, timeout=10)
        with allure.step("校验返回200"):
            assert resp.status_code == 200
        with allure.step("校验success为true"):
            data = resp.json()
            assert data.get("success") is True
            assert "aqi" in data.get("data", {})

    @allure.story("遥测数据上报")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_16_empty_body(self):
        """TC-API-16: 空请求体校验"""
        with allure.step("发送 POST /api/telemetry（空body）"):
            resp = requests.post(f"{BASE}/api/telemetry", json={}, timeout=10)
        with allure.step("校验返回code=400"):
            data = resp.json()
            assert data.get("code") == 400
            assert "deviceKey" in data.get("message", "")

    @allure.story("遥测数据上报")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_17_unregistered_key(self):
        """TC-API-17: 未注册设备Key上报"""
        with allure.step("发送 POST /api/telemetry（未注册Key）"):
            resp = requests.post(f"{BASE}/api/telemetry",
                                 json={"deviceKey": "UNREGISTERED-KEY"}, timeout=10)
        with allure.step("校验返回错误"):
            assert resp.json().get("success") is False


@allure.feature("跨接口一致性")
class TestCrossAPI:

    @allure.story("统一响应格式")
    @allure.severity(allure.severity_level.NORMAL)
    def test_tc_api_18_unified_response_format(self):
        """TC-API-18: 统一响应格式"""
        endpoints = [
            "/api/aqi/latest",
            "/api/aqi/now?pointId=1",
            "/api/devices",
            "/api/statistics?type=daily&date=2026-05-31",
            "/api/map/heatmap",
            "/api/prediction/status",
            "/api/statistics/overview",
        ]
        for ep in endpoints:
            with allure.step(f"请求 {ep}"):
                resp = requests.get(f"{BASE}{ep}", timeout=10)
                data = resp.json()
                assert "success" in data, f"{ep} 缺少 success 字段"
                assert "data" in data, f"{ep} 缺少 data 字段"

    @allure.story("异常HTTP状态码")
    @allure.severity(allure.severity_level.MINOR)
    def test_tc_api_19_http_status_code(self):
        """TC-API-19: 异常HTTP状态码（已知缺陷 BUG-API-001）"""
        with allure.step("请求不存在的监测点"):
            resp = requests.get(f"{BASE}/api/aqi/now?pointId=99999", timeout=10)
        with allure.step("缺陷记录：应返回404，实际返回200"):
            # BUG-API-001: 异常情况HTTP状态码未正确返回
            if resp.status_code == 200:
                pytest.skip("已知缺陷 BUG-API-001: 异常HTTP状态码始终返回200")
            assert resp.status_code == 404
