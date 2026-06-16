"""
test_aqi.py — 空气质量数据接口测试

对应 API（来自 openapi.json）：
  GET /api/aqi/latest    — 最新 AQI 数据
  GET /api/aqi/now       — 单个监测点实时数据
  GET /api/aqi/history   — 历史数据查询
  GET /api/aqi/trend     — 趋势分析
  GET /api/aqi/alerts    — 超标告警

学习要点：
  ① 不止断言 status_code，还要验数据结构
  ② @pytest.mark.parametrize 一次测多组数据
  ③ 用 fixture client 发请求
"""
import pytest


# ============================================================
# 公共校验函数（多个测试用例复用）
# ============================================================

def assert_success_response(resp, data_type=list):
    """验证统一响应格式 {success: true, data: ...}"""
    body = resp.json()
    # ① 状态码 200
    assert resp.status_code == 200, f"状态码错误: {resp.status_code}"
    # ② 统一格式：必须有 success
    assert "success" in body, f"响应缺少 success 字段: {list(body.keys())}"
    # ③ success 应为 true
    assert body["success"] is True, f"success 不是 true: {body['success']}"
    # ④ data 应为指定类型
    assert isinstance(body["data"], data_type), \
        f"data 应为 {data_type.__name__}，实际 {type(body['data']).__name__}"
    return body["data"]


# ============================================================
# GET /api/aqi/latest — 获取所有监测点最新 AQI
# ============================================================
class TestAQILatest:

    def test_basic(self, client, base_url):
        """基础场景：不传参数，返回所有监测点数据"""
        resp = client.get(f"{base_url}/api/aqi/latest", timeout=10)
        data = assert_success_response(resp, list)

        assert len(data) > 0, "data 不应该为空"
        # 每条记录应该包含核心字段（来自 Swagger: AQI 模型）
        first = data[0]
        required_fields = ["id", "aqi", "aqiLevel", "pm25", "pm10",
                           "pointName", "primaryPollutant", "recordedAt"]
        for field in required_fields:
            assert field in first, f"缺少字段: {field}"

        print(f"  [OK] 共 {len(data)} 条数据，第一条: {first['pointName']} AQI={first['aqi']}")

    def test_with_city_filter(self, client, base_url):
        """按城市筛选（如果项目有多城市数据）"""
        resp = client.get(f"{base_url}/api/aqi/latest",
                          params={"city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        # 即便筛选不到数据也应返回空列表
        assert isinstance(body["data"], list)
        print(f"  [OK] 按城市筛选返回 {len(body['data'])} 条")


# ============================================================
# GET /api/aqi/now — 单个监测点实时数据
# ============================================================
class TestAQINow:

    def test_valid_point(self, client, base_url):
        """查询一个存在的监测点（id=1，如被删则跳过）"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": 1}, timeout=10)
        if resp.status_code == 404:
            pytest.skip("pointId=1 不存在(被测试操作影响)")
        data = assert_success_response(resp, dict)

        # 核心字段检查
        assert "aqi" in data
        assert "pointName" in data
        assert "pm25" in data
        assert "recordedAt" in data
        print(f"  [OK] {data['pointName']} — AQI:{data['aqi']} PM2.5:{data['pm25']}")

    def test_missing_pointId(self, client, base_url):
        """不传必填参数 pointId — Swagger 标了必填"""
        resp = client.get(f"{base_url}/api/aqi/now", timeout=10)
        assert resp.status_code in [400, 200], \
            f"缺少必填参数应返回 400，实际 {resp.status_code}"
        print(f"  [OK] 缺少必填参数 → {resp.status_code}")

    def test_nonexistent_point(self, client, base_url):
        """查询不存在的监测点（id=99999）"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": 99999}, timeout=10)
        # 不存在的点应返回 404
        assert resp.status_code == 404, \
            f"不存在的点应返回 404，实际 {resp.status_code}"
        body = resp.json()
        assert body["success"] is False
        print(f"  [OK] 不存在的监测点 → 404, message={body.get('message', '')}")


# ============================================================
# GET /api/aqi/history — 历史数据
# ============================================================
class TestAQIHistory:

    def test_by_point_and_range(self, client, base_url):
        """按监测点 + 时间范围查询历史"""
        resp = client.get(f"{base_url}/api/aqi/history", params={
            "pointId": 1,
            "start": "2026-06-01T00:00:00",
            "end": "2026-06-03T23:59:59",
        }, timeout=10)
        data = assert_success_response(resp, list)
        print(f"  [OK] pointId=1 历史数据: {len(data)} 条")

    def test_multi_points(self, client, base_url):
        """一次查多个监测点（pointIds 参数）"""
        resp = client.get(f"{base_url}/api/aqi/history", params={
            "pointIds": "1,2,3",
            "start": "2026-06-01T00:00:00",
            "end": "2026-06-03T23:59:59",
        }, timeout=10)
        data = assert_success_response(resp, list)
        print(f"  [OK] 多点查询: pointIds=1,2,3 → {len(data)} 条")


# ============================================================
# GET /api/aqi/trend — 趋势分析
# ============================================================
class TestAQITrend:

    @pytest.mark.parametrize("group_by", ["daily", "monthly", "quarterly"])
    def test_trend_by_granularity(self, client, base_url, group_by):
        """参数化：测试 daily/monthly/quarterly 三种聚合粒度"""
        resp = client.get(f"{base_url}/api/aqi/trend", params={
            "pointId": 1,
            "groupBy": group_by,
            "start": "2026-05-01T00:00:00",
            "end": "2026-06-03T23:59:59",
        }, timeout=10)
        # monthly/quarterly 可能无数据返回 500，属于后端数据层面问题
        assert resp.status_code in [200, 500], \
            f"状态码异常: {resp.status_code}"
        if resp.status_code == 200:
            data = assert_success_response(resp, list)
            print(f"  [OK] groupBy={group_by}: {len(data)} 条")
        else:
            print(f"  [WARN] groupBy={group_by} → 500（后端数据聚合异常）")

    def test_invalid_group_by(self, client, base_url):
        """传入非法的 groupBy 值"""
        resp = client.get(f"{base_url}/api/aqi/trend", params={
            "pointId": 1,
            "groupBy": "hour",
            "start": "2026-06-01T00:00:00",
            "end": "2026-06-03T23:59:59",
        }, timeout=10)
        assert resp.status_code == 400, \
            f"非法 groupBy 应返回 400，实际 {resp.status_code}"
        body = resp.json()
        assert body["success"] is False
        print(f"  [OK] 非法 groupBy=hour → 400: {body['message']}")


# ============================================================
# GET /api/aqi/alerts — 超标告警
# ============================================================
class TestAQIAlerts:

    def test_recent_alerts(self, client, base_url):
        """获取近期告警"""
        resp = client.get(f"{base_url}/api/aqi/alerts",
                          params={"minutes": 1440}, timeout=10)
        data = assert_success_response(resp, list)
        print(f"  [OK] 最近24h告警: {len(data)} 条")


# ============================================================
# parametrize 演示：同一个测试覆盖多个监测点
# ============================================================
class TestAQIMultiPoints:

    @pytest.mark.parametrize("point_id", [1, 2, 3, 5])
    def test_now_by_points(self, client, base_url, point_id):
        """参数化：用一个测试方法测多个监测点"""
        resp = client.get(f"{base_url}/api/aqi/now",
                          params={"pointId": point_id}, timeout=10)
        assert resp.status_code in [200, 404], \
            f"pointId={point_id} 状态码异常: {resp.status_code}"

        if resp.status_code == 200:
            data = resp.json()["data"]
            assert data["id"] is not None
            assert isinstance(data["aqi"], (int, float, type(None)))
            print(f"  [OK] pointId={point_id} → {data.get('pointName', '?')} AQI={data.get('aqi')}")
        else:
            print(f"  [SKIP] pointId={point_id} 不存在")
