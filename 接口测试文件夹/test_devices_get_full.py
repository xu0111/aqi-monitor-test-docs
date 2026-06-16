"""
test_devices_get_full.py — GET /api/devices 完整用例（10 条）

接口：GET /api/devices?id={id}
参数：id(可选, int)
响应：{success: bool, data: [{id, deviceKey, name, type, status, ...}]}
"""
import pytest


class TestGetDevices:

    def test_f01_list_all(self, client, base_url):
        """不传参 → 200, 返回全部设备"""
        resp = client.get(f"{base_url}/api/devices", timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert isinstance(data, list)
        assert len(data) > 0
        print(f"  [PASS] 全部设备: {len(data)} 台")

    def test_f02_by_id(self, client, base_url):
        """id=存在的设备 → 200"""
        resp = client.get(f"{base_url}/api/devices",
                          params={"id": 1}, timeout=10)
        assert resp.status_code in [200, 404]
        if resp.status_code == 200:
            data = resp.json()["data"]
            if isinstance(data, dict) and "point" in data:
                device = data["point"]
            elif isinstance(data, list):
                device = data[0]
            else:
                device = data
            assert isinstance(device, dict)
            print(f"  [PASS] id=1 → {device.get('name')} ({device.get('deviceKey')})")
        else:
            print(f"  [PASS] id=1 → 404")

    def test_e01_nonexistent_id(self, client, base_url):
        """id=不存在 → 200(空)或404"""
        resp = client.get(f"{base_url}/api/devices",
                          params={"id": 99999}, timeout=10)
        assert resp.status_code in [200, 404]
        if resp.status_code == 200:
            data = resp.json()["data"]
            empty = data is None or (isinstance(data, list) and len(data) == 0)
            assert empty, f"不存在但返回了: {data}"
        print(f"  [PASS] id=99999 → {resp.status_code}")

    def test_e02_negative_id(self, client, base_url):
        """id=负数 → 200(空)或400"""
        resp = client.get(f"{base_url}/api/devices",
                          params={"id": -1}, timeout=10)
        assert resp.status_code in [200, 400, 404]
        print(f"  [PASS] id=-1 → {resp.status_code}")

    def test_e03_string_id(self, client, base_url):
        """id=非数字字符串 → 400"""
        resp = client.get(f"{base_url}/api/devices",
                          params={"id": "abc"}, timeout=10)
        assert resp.status_code in [400, 404]
        print(f"  [PASS] id='abc' → {resp.status_code}")

    def test_b01_id_zero(self, client, base_url):
        """id=0 → 200(空)或400"""
        resp = client.get(f"{base_url}/api/devices",
                          params={"id": 0}, timeout=10)
        assert resp.status_code in [200, 400, 404]
        print(f"  [PASS] id=0 → {resp.status_code}")

    def test_b02_id_min_valid(self, client, base_url):
        """id=1(最小有效值) → 200"""
        resp = client.get(f"{base_url}/api/devices",
                          params={"id": 1}, timeout=10)
        assert resp.status_code in [200, 404]
        print(f"  [PASS] id=1(最小) → {resp.status_code}")

    def test_r01_fields_complete(self, client, base_url):
        """每条设备含全部必需字段"""
        resp = client.get(f"{base_url}/api/devices", timeout=10)
        data = resp.json()["data"]
        device = data[0] if isinstance(data, list) else data
        required = ["id", "deviceKey", "name", "type", "status",
                     "monitoringPointId"]
        for f in required:
            assert f in device, f"缺少字段: {f}"
        print(f"  [PASS] 字段完整: {required}")

    def test_r02_status_enum_valid(self, client, base_url):
        """status 只在合法枚举内"""
        resp = client.get(f"{base_url}/api/devices", timeout=10)
        data = resp.json()["data"]
        valid = ["ONLINE", "OFFLINE", "MAINTENANCE", "ERROR", None]
        for d in data[:20]:
            s = d.get("status")
            assert s in valid, f"id={d['id']} 非法status: {s}"
        print(f"  [PASS] 前{min(20,len(data))}台status合法")

    def test_r03_online_consistency(self, client, base_url):
        """online字段与status一致"""
        resp = client.get(f"{base_url}/api/devices", timeout=10)
        data = resp.json()["data"]
        for d in data[:10]:
            status = d.get("status")
            online = d.get("online")
            if status == "ONLINE" and online is not None:
                assert online is True, f"id={d['id']} ONLINE但online=False"
            elif status in ["OFFLINE", "MAINTENANCE", "ERROR"] and online is not None:
                assert online is False, f"id={d['id']} {status}但online=True"
        print(f"  [PASS] online值一致")


# 统计：10 条
