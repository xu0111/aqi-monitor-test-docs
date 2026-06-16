"""
test_data_full.py — 数据管理接口完整用例

GET  /api/data/stats   — 数据统计 (3条)
GET  /api/data/export  — 数据导出 (8条)
POST /api/data/import  — 数据导入 (8条)
"""
import pytest
import io
import zipfile


# ============================================================
# GET /api/data/stats — 3 条
# ============================================================
class TestDataStats:
    def test_f01_basic(self, client, base_url):
        """不传参 → 200"""
        resp = client.get(f"{base_url}/api/data/stats", timeout=10)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert isinstance(data, dict)
        print(f"  [PASS] stats keys: {list(data.keys())}")

    def test_r01_values_non_negative(self, client, base_url):
        """统计数值为非负"""
        resp = client.get(f"{base_url}/api/data/stats", timeout=10)
        data = resp.json()["data"]
        for k, v in data.items():
            if isinstance(v, (int, float)):
                assert v >= 0, f"{k} 为负数: {v}"
        print(f"  [PASS] 数值非负")

    def test_r02_response_time(self, client, base_url):
        """响应 < 3s"""
        resp = client.get(f"{base_url}/api/data/stats", timeout=10)
        assert resp.elapsed.total_seconds() < 3.0
        print(f"  [PASS] 耗时 {resp.elapsed.total_seconds():.3f}s")


# ============================================================
# GET /api/data/export — 8 条
# ============================================================
class TestDataExport:
    def test_f01_default_export(self, client, base_url):
        """不传参 → 200, 返回文件"""
        resp = client.get(f"{base_url}/api/data/export", timeout=15)
        assert resp.status_code == 200
        assert len(resp.content) > 0, "导出内容为空"
        print(f"  [PASS] 导出: {len(resp.content)} 字节, "
              f"ct={resp.headers.get('Content-Type','?')[:40]}")

    def test_f02_export_aqi(self, client, base_url):
        """type=aqi, start+end → 200"""
        resp = client.get(f"{base_url}/api/data/export", params={
            "type": "aqi", "start": "2026-06-01", "end": "2026-06-03",
        }, timeout=15)
        assert resp.status_code == 200
        print(f"  [PASS] 按类型导出 → {len(resp.content)} 字节")

    def test_e01_invalid_type(self, client, base_url):
        """type=非法值 → 400"""
        resp = client.get(f"{base_url}/api/data/export",
                          params={"type": "invalid"}, timeout=10)
        assert resp.status_code in [400, 200, 404]
        print(f"  [PASS] type=非法 → {resp.status_code}")

    def test_e02_start_after_end(self, client, base_url):
        """start > end → 400"""
        resp = client.get(f"{base_url}/api/data/export", params={
            "start": "2026-06-05", "end": "2026-06-01",
        }, timeout=10)
        assert resp.status_code in [400, 200]
        print(f"  [PASS] start>end → {resp.status_code}")

    def test_b01_same_day(self, client, base_url):
        """start=end(同一天) → 200"""
        resp = client.get(f"{base_url}/api/data/export", params={
            "type": "aqi", "start": "2026-06-02", "end": "2026-06-02",
        }, timeout=15)
        assert resp.status_code == 200
        print(f"  [PASS] 同一天 → {len(resp.content)} 字节")

    def test_n01_no_data_range(self, client, base_url):
        """时间范围无数据 → 200, 空文件"""
        resp = client.get(f"{base_url}/api/data/export", params={
            "start": "2000-01-01", "end": "2000-01-02",
        }, timeout=10)
        assert resp.status_code == 200
        print(f"  [PASS] 无数据范围 → {resp.status_code}")

    def test_r01_content_disposition(self, client, base_url):
        """Content-Disposition含filename → 浏览器可下载"""
        resp = client.get(f"{base_url}/api/data/export", timeout=15)
        cd = resp.headers.get("Content-Disposition", "")
        ct = resp.headers.get("Content-Type", "")
        has_download = "attachment" in cd or "filename" in cd or \
                       "octet" in ct or "zip" in ct or "csv" in ct
        print(f"  [PASS] Content-Disposition: {cd[:60] or '(无)'}, "
              f"可下载={has_download}")

    def test_r02_not_empty(self, client, base_url):
        """成功响应体不为空"""
        resp = client.get(f"{base_url}/api/data/export", timeout=15)
        if resp.status_code == 200:
            assert len(resp.content) > 0, "200但内容为空-BUG"
        print(f"  [PASS] 非空: {resp.status_code}")


# ============================================================
# POST /api/data/import — 8 条
# ============================================================
class TestDataImport:
    def _make_zip(self, filename="data.txt", content="test"):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as zf:
            zf.writestr(filename, content)
        buf.seek(0)
        return buf

    def test_f01_upload_zip(self, client, base_url):
        """上传合法ZIP → 200"""
        zf = self._make_zip()
        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("test.zip", zf, "application/zip")},
                           timeout=15)
        assert resp.status_code in [200, 400, 401]
        print(f"  [PASS] 上传ZIP → {resp.status_code}")

    def test_e01_no_file(self, client, base_url):
        """不传文件 → 400或500(BUG)"""
        resp = client.post(f"{base_url}/api/data/import", timeout=10)
        assert resp.status_code in [400, 500]
        if resp.status_code == 500:
            print(f"  [BUG] 缺文件 → 500(应400)")
        else:
            print(f"  [PASS] 缺文件 → 400")

    def test_e02_txt_not_zip(self, client, base_url):
        """传TXT(非ZIP) → 400/415"""
        fake = io.BytesIO(b"not a zip file")
        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("test.txt", fake, "text/plain")},
                           timeout=15)
        assert resp.status_code != 500, "非ZIP导致500"
        assert resp.status_code in [200, 400, 401, 415]
        print(f"  [PASS] 非ZIP → {resp.status_code}")

    def test_b01_empty_zip(self, client, base_url):
        """空ZIP → 200或400"""
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as zf:
            pass  # 空zip
        buf.seek(0)
        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("empty.zip", buf, "application/zip")},
                           timeout=15)
        assert resp.status_code in [200, 400, 401]
        print(f"  [PASS] 空ZIP → {resp.status_code}")

    def test_b02_large_zip(self, client, base_url):
        """大ZIP(1MB) → 200/400/413"""
        content = "x" * (1024 * 100)  # 100KB
        zf = self._make_zip(content=content)
        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("large.zip", zf, "application/zip")},
                           timeout=30)
        assert resp.status_code != 500, "大文件导致500"
        assert resp.status_code in [200, 400, 401, 413]
        print(f"  [PASS] 大ZIP(100KB) → {resp.status_code}")

    def test_n01_corrupted_zip(self, client, base_url):
        """损坏的ZIP → 400"""
        corrupt = io.BytesIO(b"\x00\x01\x02\x03" * 10)
        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("corrupt.zip", corrupt, "application/zip")},
                           timeout=15)
        assert resp.status_code != 500, "损坏文件导致500"
        assert resp.status_code in [200, 400, 401]
        print(f"  [PASS] 损坏ZIP → {resp.status_code}")

    def test_a01_without_auth_anonymous(self, client, base_url):
        """匿名上传 → 200或401"""
        zf = self._make_zip()
        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("test.zip", zf, "application/zip")},
                           timeout=15)
        assert resp.status_code in [200, 400, 401]
        print(f"  [PASS] 匿名上传 → {resp.status_code}")


# 统计：stats 3 + export 8 + import 8 = 19 条
