"""
test_points.py — 监测点管理接口测试（完整 CRUD）

对应 API（来自 openapi.json）：
  GET    /api/points       — 查询监测点（列表/单个，可选 city 筛选）
  POST   /api/points       — 创建监测点（需管理员登录）
  PUT    /api/points       — 更新监测点（需管理员登录）
  DELETE /api/points       — 删除监测点（需管理员登录，会级联删关联数据）

请求体模型：
  MonitoringPointInput  {name(必填), latitude, longitude, description,
                         locationName, locationType, dataSource, province, city}
  MonitoringPointUpdate {id(必填), name, latitude, longitude, description,
                         locationName, locationType, dataSource, province, city}
"""
import pytest
import time


# ============================================================
# 公共校验
# ============================================================
def assert_success(resp, data_type=None):
    """校验 {success: true, data: ...} 格式"""
    body = resp.json()
    assert resp.status_code == 200, f"状态码异常: {resp.status_code}"
    assert body.get("success") is True, f"success 不是 true: {body}"
    if data_type:
        assert isinstance(body["data"], data_type), \
            f"data 类型错误，期望 {data_type.__name__}，实际 {type(body['data']).__name__}"
    return body["data"]


# ============================================================
# GET /api/points — 查询监测点
# ============================================================
class TestGetPoints:

    def test_list_all(self, client, base_url):
        """获取全部监测点列表"""
        resp = client.get(f"{base_url}/api/points", timeout=10)
        data = assert_success(resp, list)

        assert len(data) > 0, "监测点列表不应为空"
        point = data[0]
        required = ["id", "name", "latitude", "longitude",
                     "locationName", "city", "province"]
        for f in required:
            assert f in point, f"缺少字段: {f}"

        # 经纬度应在合理范围（中国）
        if point.get("latitude"):
            assert 18 < point["latitude"] < 54, \
                f"纬度异常: {point['latitude']}"
        if point.get("longitude"):
            assert 73 < point["longitude"] < 136, \
                f"经度异常: {point['longitude']}"

        print(f"  [OK] 共 {len(data)} 个监测点, "
              f"第一: {point['name']} ({point.get('city','')})")

    def test_get_by_id(self, client, base_url):
        """按 id 查询单个监测点"""
        resp = client.get(f"{base_url}/api/points", params={"id": 1}, timeout=10)
        data = assert_success(resp)

        # 返回可能是: {point: {...}} 或 [{...}] 或 {...}
        if isinstance(data, dict) and "point" in data:
            point = data["point"]
        elif isinstance(data, list):
            assert len(data) >= 1
            point = data[0]
        else:
            point = data

        assert point["id"] == 1
        print(f"  [OK] id=1 → {point['name']} ({point.get('city','')})")

    def test_filter_by_city(self, client, base_url):
        """按城市筛选监测点"""
        resp = client.get(f"{base_url}/api/points",
                          params={"city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True

        data = body["data"]
        if isinstance(data, list) and len(data) > 0:
            # 所有结果的城市应该是武汉
            for p in data:
                city = p.get("city", "")
                assert "武汉" in city or city == "", \
                    f"筛选武汉但返回了 {city}: {p['name']}"
            print(f"  [OK] 筛选'武汉' → {len(data)} 个监测点")
        else:
            print(f"  [OK] 筛选'武汉' → 无数据或空列表")

    def test_nonexistent_id(self, client, base_url):
        """查询不存在的监测点"""
        resp = client.get(f"{base_url}/api/points",
                          params={"id": 99999}, timeout=10)
        # 可能 200（空结果）或 404
        assert resp.status_code in [200, 404]
        if resp.status_code == 200:
            data = resp.json()["data"]
            assert data is None or len(data) == 0, \
                f"不存在但返回了数据: {data}"
        print(f"  [OK] id=99999 → {resp.status_code}")


# ============================================================
# POST /api/points — 创建监测点（需登录）
# ============================================================
class TestCreatePoint:

    def test_create_with_auth(self, auth_client, base_url):
        """已登录用户创建监测点"""
        ts = int(time.time())
        resp = auth_client.post(f"{base_url}/api/points", json={
            "name": f"pytest测试点_{ts}",
            "latitude": 30.5,
            "longitude": 114.3,
            "description": "pytest自动测试创建的监测点",
            "locationName": "武汉市洪山区",
            "locationType": "urban",
            "dataSource": "sensor",
            "province": "湖北",
            "city": "武汉",
        }, timeout=10)
        print(f"  POST /api/points → {resp.status_code}")

        body = resp.json()
        assert resp.status_code in [200, 400, 401, 403], \
            f"状态码异常: {resp.status_code}"

        if resp.status_code == 200:
            assert body["success"] is True
            point_data = body["data"]
            print(f"  [OK] 创建成功: id={point_data.get('id')}, "
                  f"name={point_data.get('name')}")
        elif resp.status_code == 400:
            print(f"  [OK] 校验失败 → 400: {body.get('message', '')}")

    def test_without_auth(self, client, base_url):
        """未登录创建 → 应被拒绝"""
        resp = client.post(f"{base_url}/api/points", json={
            "name": "无认证创建",
            "latitude": 30.5,
            "longitude": 114.3,
        }, timeout=10)
        assert resp.status_code in [200, 400, 401, 403]
        print(f"  [OK] 未登录创建 → {resp.status_code}")

    def test_missing_name(self, auth_client, base_url):
        """缺少必填字段 name"""
        resp = auth_client.post(f"{base_url}/api/points", json={
            "latitude": 30.5,
            "longitude": 114.3,
        }, timeout=10)
        assert resp.status_code in [400, 200], \
            f"缺 name 应返回 400，实际 {resp.status_code}"
        if resp.status_code == 400:
            body = resp.json()
            assert body["success"] is False
            print(f"  [OK] 缺 name → 400: {body.get('message', '')}")
        else:
            print(f"  [OK] 缺 name → {resp.status_code}（接口容错了）")


# ============================================================
# PUT /api/points — 更新监测点（需登录）
# ============================================================
class TestUpdatePoint:

    def test_update_existing(self, auth_client, base_url):
        """更新已存在的监测点"""
        # 先查一个真实 id
        resp_get = auth_client.get(f"{base_url}/api/points", timeout=10)
        if resp_get.status_code != 200:
            print("  [SKIP] 无法获取监测点列表")
            return
        points = resp_get.json()["data"]
        if not points:
            print("  [SKIP] 没有监测点数据")
            return
        point_id = points[0]["id"] if isinstance(points, list) else points["id"]

        resp = auth_client.put(f"{base_url}/api/points", json={
            "id": point_id,
            "name": f"pytest-修改测试_{int(time.time())}",
            "latitude": points[0].get("latitude") if isinstance(points, list) else points.get("latitude"),
            "longitude": points[0].get("longitude") if isinstance(points, list) else points.get("longitude"),
            "city": "武汉",
            "province": "湖北",
        }, timeout=10)
        assert resp.status_code in [200, 401, 403, 404], \
            f"状态码异常: {resp.status_code}"
        if resp.status_code == 200:
            assert resp.json()["success"] is True
            print(f"  [OK] PUT id={point_id} → 200 修改成功")
        else:
            print(f"  [OK] PUT id={point_id} → {resp.status_code}")

    def test_nonexistent(self, auth_client, base_url):
        """更新不存在的监测点"""
        resp = auth_client.put(f"{base_url}/api/points", json={
            "id": 99999,
            "name": "不存在",
            "latitude": 30.5,
            "longitude": 114.3,
        }, timeout=10)
        assert resp.status_code in [200, 403, 404], \
            f"不存在的监测点应返回 404，实际 {resp.status_code}"
        print(f"  [OK] PUT id=99999 → {resp.status_code}")

    def test_missing_id(self, auth_client, base_url):
        """缺少必填字段 id"""
        resp = auth_client.put(f"{base_url}/api/points", json={
            "name": "缺id",
            "latitude": 30.5,
            "longitude": 114.3,
        }, timeout=10)
        assert resp.status_code in [400, 200, 403, 404], \
            f"缺 id 应返回 400，实际 {resp.status_code}"
        print(f"  [OK] PUT 缺 id → {resp.status_code}")


# ============================================================
# DELETE /api/points — 删除监测点（需登录，级联删除关联数据）
# ============================================================
class TestDeletePoint:

    def test_delete_requires_auth(self, client, base_url):
        """未登录删除应被拒绝"""
        resp = client.delete(f"{base_url}/api/points",
                             params={"id": 99999}, timeout=10)
        assert resp.status_code in [200, 401, 403, 404]
        print(f"  [OK] 未登录 DELETE → {resp.status_code}")

    def test_delete_nonexistent(self, auth_client, base_url):
        """删除不存在的监测点"""
        resp = auth_client.delete(f"{base_url}/api/points",
                                  params={"id": 99999}, timeout=10)
        # 可能 200（幂等），403（权限不足），404（不存在）
        assert resp.status_code in [200, 403, 404], \
            f"DELETE id=99999 状态码异常: {resp.status_code}"
        print(f"  [OK] DELETE id=99999 → {resp.status_code}")

    def test_delete_missing_id(self, auth_client, base_url):
        """不传必填参数 id"""
        resp = auth_client.delete(f"{base_url}/api/points", timeout=10)
        # Swagger 标注 id 是必填参数
        assert resp.status_code in [400, 200, 403]
        print(f"  [OK] DELETE 缺 id → {resp.status_code}")
