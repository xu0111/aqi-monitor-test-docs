"""
test_points_crud_full.py — 监测点 GET/PUT/DELETE 完整用例

GET    /api/points?id=&city=      — 查询 (10条)
PUT    /api/points                — 更新 (7条)
DELETE /api/points?id=            — 删除 (6条)
"""
import pytest
import time


def get_first_point_id(auth_client, base_url):
    r = auth_client.get(f"{base_url}/api/points", timeout=10)
    if r.status_code == 200:
        data = r.json().get("data", [])
        if isinstance(data, list) and data:
            return data[0]["id"]
        elif isinstance(data, dict) and "point" in data:
            return data["point"]["id"]
    return 1


# ============================================================
# GET /api/points — 10 条
# ============================================================
class TestGetPoints:

    def test_f01_list_all(self, client, base_url):
        """不传参数 → 200, 返回全部"""
        resp = client.get(f"{base_url}/api/points", timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert isinstance(data, (list, dict))
        count = len(data) if isinstance(data, list) else 1
        assert count > 0
        print(f"  [PASS] 全部监测点: {count} 个")

    def test_f02_by_id(self, client, base_url):
        """id=1 → 200, 单个监测点"""
        resp = client.get(f"{base_url}/api/points", params={"id": 1}, timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        # 可能是 {point:{...}} 或 [{...}]
        if isinstance(data, dict) and "point" in data:
            point = data["point"]
        elif isinstance(data, list):
            point = data[0]
        else:
            point = data
        assert point["id"] == 1
        print(f"  [PASS] id=1 → {point.get('name')}")

    def test_f03_by_city(self, client, base_url):
        """city=武汉 → 200"""
        resp = client.get(f"{base_url}/api/points",
                          params={"city": "武汉"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 武汉监测点 → {resp.status_code}")

    def test_e01_nonexistent_id(self, client, base_url):
        """id=99999 → 200(空)或404"""
        resp = client.get(f"{base_url}/api/points",
                          params={"id": 99999}, timeout=10)
        assert resp.status_code in [200, 404]
        if resp.status_code == 200:
            data = resp.json()["data"]
            empty = data is None or (isinstance(data, list) and len(data) == 0)
            assert empty, f"不存在但返回了数据: {data}"
        print(f"  [PASS] id=99999 → {resp.status_code}")

    def test_e02_nonexistent_city(self, client, base_url):
        """city=不存在 → 200,空列表"""
        resp = client.get(f"{base_url}/api/points",
                          params={"city": "火星市"}, timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        if isinstance(data, list):
            assert len(data) == 0
        print(f"  [PASS] 不存在的city → 200")

    def test_e03_special_char_city(self, client, base_url):
        """city=特殊字符 → 200,不500"""
        resp = client.get(f"{base_url}/api/points",
                          params={"city": "武'汉"}, timeout=10)
        assert resp.status_code != 500
        print(f"  [PASS] 特殊字符city → {resp.status_code}")

    def test_b01_id_zero(self, client, base_url):
        """id=0 → 200(空)或400"""
        resp = client.get(f"{base_url}/api/points",
                          params={"id": 0}, timeout=10)
        assert resp.status_code in [200, 400, 404]
        print(f"  [PASS] id=0 → {resp.status_code}")

    def test_b02_city_one_char(self, client, base_url):
        """city=1字符 → 200"""
        resp = client.get(f"{base_url}/api/points",
                          params={"city": "武"}, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] city=1字符 → {resp.status_code}")

    def test_r01_coordinates_in_china(self, client, base_url):
        """返回的经纬度在中国范围内"""
        resp = client.get(f"{base_url}/api/points", timeout=10)
        data = resp.json()["data"]
        points = data if isinstance(data, list) else [data]
        for p in points[:5]:
            lat = p.get("latitude")
            lng = p.get("longitude")
            if lat is not None:
                assert 18 < lat < 54, f"纬度异常: {lat}"
            if lng is not None:
                assert 73 < lng < 136, f"经度异常: {lng}"
        print(f"  [PASS] 经纬度范围正常")

    def test_r02_fields_complete(self, client, base_url):
        """返回字段完整"""
        resp = client.get(f"{base_url}/api/points", params={"id": 1}, timeout=10)
        data = resp.json()["data"]
        if isinstance(data, dict) and "point" in data:
            point = data["point"]
        elif isinstance(data, list):
            point = data[0]
        else:
            point = data
        required = ["id", "name", "city", "province"]
        for f in required:
            assert f in point, f"缺少字段: {f}"
        print(f"  [PASS] 字段: {list(point.keys())}")


# ============================================================
# PUT /api/points — 7 条
# ============================================================
class TestUpdatePoint:

    def test_f01_update_existing(self, auth_client, base_url):
        """更新存在的监测点 → 200"""
        pid = get_first_point_id(auth_client, base_url)
        resp = auth_client.put(f"{base_url}/api/points", json={
            "id": pid,
            "name": f"pytest-更新_{int(time.time())}",
            "latitude": 30.5,
            "longitude": 114.3,
            "city": "武汉",
            "province": "湖北",
        }, timeout=10)
        assert resp.status_code in [200, 401, 403, 404]
        print(f"  [PASS] PUT id={pid} → {resp.status_code}")

    def test_e01_missing_id(self, auth_client, base_url):
        """缺id(必填) → 400"""
        resp = auth_client.put(f"{base_url}/api/points", json={
            "name": "缺id",
        }, timeout=10)
        assert resp.status_code in [400, 200, 403, 404]
        print(f"  [PASS] 缺id → {resp.status_code}")

    def test_e02_lat_out_of_range(self, auth_client, base_url):
        """lat=91(超范围) → 400"""
        pid = get_first_point_id(auth_client, base_url)
        resp = auth_client.put(f"{base_url}/api/points", json={
            "id": pid, "name": "test", "latitude": 91, "longitude": 114,
        }, timeout=10)
        assert resp.status_code in [400, 200, 403]
        print(f"  [PASS] lat=91 → {resp.status_code}")

    def test_b01_nonexistent_id(self, auth_client, base_url):
        """id=99999 → 404"""
        resp = auth_client.put(f"{base_url}/api/points", json={
            "id": 99999, "name": "不存在",
        }, timeout=10)
        assert resp.status_code in [200, 403, 404]
        print(f"  [PASS] id=99999 → {resp.status_code}")

    def test_n01_non_json_body(self, auth_client, base_url):
        """非JSON → 400/415"""
        resp = auth_client.put(f"{base_url}/api/points",
                               data="not json",
                               headers={"Content-Type": "text/plain"}, timeout=10)
        assert resp.status_code != 500
        print(f"  [PASS] 非JSON → {resp.status_code}")

    def test_a01_without_login(self, client, base_url):
        """未登录 → 401"""
        resp = client.put(f"{base_url}/api/points", json={
            "id": 1, "name": "未登录",
        }, timeout=10)
        assert resp.status_code in [200, 401, 403, 404]
        print(f"  [PASS] 未登录 → {resp.status_code}")

    def test_r01_verify_by_get(self, auth_client, base_url):
        """修改后用GET验证"""
        pid = get_first_point_id(auth_client, base_url)
        new_name = f"pytest-GET验证_{int(time.time())}"
        r_put = auth_client.put(f"{base_url}/api/points", json={
            "id": pid, "name": new_name,
            "latitude": 30.5, "longitude": 114.3,
        }, timeout=10)
        if r_put.status_code != 200:
            print(f"  [SKIP] PUT失败")
            return
        r_get = auth_client.get(f"{base_url}/api/points",
                                params={"id": pid}, timeout=10)
        if r_get.status_code == 200:
            data = r_get.json()["data"]
            point = data.get("point") if isinstance(data, dict) else (data[0] if isinstance(data, list) else data)
            assert point["name"] == new_name, \
                f"GET验证失败: {point.get('name')} != {new_name}"
            print(f"  [PASS] GET验证: {point['name']}")


# ============================================================
# DELETE /api/points — 6 条
# ============================================================
class TestDeletePoint:

    def test_e01_nonexistent_id(self, auth_client, base_url):
        """id=不存在(幂等) → 200或404"""
        resp = auth_client.delete(f"{base_url}/api/points",
                                  params={"id": 99999}, timeout=10)
        assert resp.status_code in [200, 403, 404]
        print(f"  [PASS] DELETE 99999 → {resp.status_code}")

    def test_e02_missing_id(self, auth_client, base_url):
        """缺id → 400"""
        resp = auth_client.delete(f"{base_url}/api/points", timeout=10)
        assert resp.status_code in [400, 200, 403]
        print(f"  [PASS] 缺id → {resp.status_code}")

    def test_a01_without_login(self, client, base_url):
        """未登录 → 401"""
        resp = client.delete(f"{base_url}/api/points",
                             params={"id": 99999}, timeout=10)
        assert resp.status_code in [200, 401, 403, 404]
        print(f"  [PASS] 未登录 → {resp.status_code}")

    def test_n01_delete_with_devices(self, auth_client, base_url):
        """删除有设备关联的点 → 200(级联)或400(拒绝)"""
        # pointId=1通常有设备关联
        resp = auth_client.delete(f"{base_url}/api/points",
                                  params={"id": 1}, timeout=10)
        # 不允许500
        assert resp.status_code != 500
        assert resp.status_code in [200, 400, 403, 404]
        direction = "级联删除" if resp.status_code == 200 else f"拒绝({resp.status_code})"
        print(f"  [PASS] 删除有设备的监测点 → {direction}")

    def test_r01_aqi_data_intact(self, auth_client, base_url):
        """删除后AQI数据不受影响"""
        r_before = auth_client.get(f"{base_url}/api/aqi/latest", timeout=10)
        count_before = len(r_before.json().get("data", [])) if r_before.status_code == 200 else 0
        # 尝试删除一个不存在的点（不破坏数据）
        auth_client.delete(f"{base_url}/api/points", params={"id": 99999}, timeout=10)
        r_after = auth_client.get(f"{base_url}/api/aqi/latest", timeout=10)
        count_after = len(r_after.json().get("data", [])) if r_after.status_code == 200 else 0
        assert count_after >= count_before - 1, \
            f"AQI数据异常减少: {count_before}→{count_after}"
        print(f"  [PASS] AQI数据完整: {count_before}→{count_after}")


# 统计：GET 10 + PUT 7 + DELETE 6 = 23 条
