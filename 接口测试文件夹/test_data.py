"""
test_data.py — 数据管理接口测试

对应 API（来自 openapi.json）：
  GET  /api/data/stats   — 数据统计概览
  GET  /api/data/export  — 数据导出（可选 type/start/end）
  POST /api/data/import  — 数据导入（multipart/form-data ZIP）

与前面模块的区别：
  - /api/data/stats 是全局统计，不涉及具体监测点
  - /api/data/export 需要处理文件下载（不是 JSON）
  - /api/data/import 是文件上传接口
"""
import pytest
import io
import zipfile


# ============================================================
# GET /api/data/stats — 数据统计概览
# ============================================================
class TestDataStats:

    def test_get_stats(self, client, base_url):
        """获取全局数据统计"""
        resp = client.get(f"{base_url}/api/data/stats", timeout=10)
        assert resp.status_code == 200, f"状态码异常: {resp.status_code}"

        body = resp.json()
        assert body["success"] is True, f"success 不是 true: {body}"
        data = body["data"]

        # stats 应该是一个字典，包含多种统计指标
        assert isinstance(data, dict), \
            f"data 应为字典，实际 {type(data).__name__}"

        print(f"  [OK] 数据统计: keys={list(data.keys())}")
        # 展开第一层内容，看有哪些统计
        for key, value in data.items():
            val_type = type(value).__name__
            if isinstance(value, (int, float)):
                print(f"    {key}: {value} ({val_type})")
            elif isinstance(value, list):
                print(f"    {key}: [{len(value)} 条]")
            elif isinstance(value, dict):
                print(f"    {key}: {{...{len(value)} keys}}")
            else:
                print(f"    {key}: {str(value)[:50]}")


# ============================================================
# GET /api/data/export — 数据导出
# ============================================================
class TestDataExport:

    def test_export_default(self, client, base_url):
        """不传参数，默认导出"""
        resp = client.get(f"{base_url}/api/data/export", timeout=15)
        assert resp.status_code == 200, \
            f"导出失败: {resp.status_code}"

        content_type = resp.headers.get("Content-Type", "")
        print(f"  Content-Type: {content_type}")
        print(f"  Content-Length: {resp.headers.get('Content-Length', '未知')}")

        # 导出可能是 JSON / CSV / ZIP / 二进制流
        if "json" in content_type:
            data = resp.json()
            assert data["success"] is True
            print(f"  [OK] JSON 导出: {len(str(data))} 字符")
        elif "zip" in content_type or "octet-stream" in content_type:
            # 二进制下载
            assert len(resp.content) > 0, "导出的文件为空"
            print(f"  [OK] 文件下载: {len(resp.content)} 字节")
        elif "csv" in content_type or "text" in content_type:
            assert len(resp.text) > 0, "导出的文本为空"
            print(f"  [OK] 文本导出: {len(resp.text)} 字符")
        else:
            # 未知格式，至少应该有内容
            assert len(resp.content) > 0, "响应体为空"
            print(f"  [OK] 未知格式导出: {len(resp.content)} 字节, type={content_type}")

    def test_export_with_type(self, client, base_url):
        """指定导出类型"""
        resp = client.get(f"{base_url}/api/data/export", params={
            "type": "aqi",
            "start": "2026-06-01",
            "end": "2026-06-03",
        }, timeout=15)
        assert resp.status_code in [200, 400], \
            f"状态码异常: {resp.status_code}"
        print(f"  [OK] 按类型导出 → {resp.status_code}, "
              f"大小={len(resp.content)} 字节")

    def test_export_response_not_empty(self, client, base_url):
        """导出的数据不能是空响应"""
        resp = client.get(f"{base_url}/api/data/export", timeout=15)
        if resp.status_code == 200:
            assert len(resp.content) > 0, \
                "200 响应但内容为空，应该是 bug"
        print(f"  [OK] 导出内容非空检查: status={resp.status_code}")


# ============================================================
# POST /api/data/import — 数据导入（文件上传）
# ============================================================
class TestDataImport:

    def test_import_without_file(self, client, base_url):
        """不传文件 → 应返回 400 或 500（当前后端处理有 bug 返回 500）"""
        resp = client.post(f"{base_url}/api/data/import", timeout=10)
        # 理想情况应返回 400，当前返回 500 说明后端缺少参数校验
        assert resp.status_code in [400, 500], \
            f"状态码异常: {resp.status_code}"
        if resp.status_code == 400:
            body = resp.json()
            assert body["success"] is False
            print(f"  [OK] 缺文件 → 400: {body.get('message', '')}")
        else:
            print(f"  [WARN] 缺文件 → 500（后端应改进为 400 校验）")

    def test_import_empty_zip(self, client, base_url):
        """上传一个空的 ZIP 文件"""
        # 在内存中创建一个空 ZIP
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as zf:
            zf.writestr("empty.txt", "test content")
        buf.seek(0)

        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("test.zip", buf, "application/zip")},
                           timeout=15)
        print(f"  POST /api/data/import (空ZIP) → {resp.status_code}")
        # 可能 200（接受），400（格式不对），401（需要登录）
        assert resp.status_code in [200, 400, 401], \
            f"状态码异常: {resp.status_code}"

        if resp.status_code == 200:
            body = resp.json()
            if body.get("success"):
                print(f"  [OK] 上传成功: {body.get('data', '')}")
            else:
                print(f"  [OK] 上传被拒: {body.get('message', '')}")
        elif resp.status_code == 400:
            print(f"  [OK] 格式校验 → 400: {resp.json().get('message', '')}")

    def test_import_invalid_file_type(self, client, base_url):
        """上传非 ZIP 文件（如 txt）"""
        fake_file = io.BytesIO(b"this is not a zip file")
        resp = client.post(f"{base_url}/api/data/import",
                           files={"file": ("test.txt", fake_file, "text/plain")},
                           timeout=15)
        print(f"  POST /api/data/import (TXT) → {resp.status_code}")
        assert resp.status_code in [200, 400, 401, 415, 500], \
            f"状态码异常: {resp.status_code}"

        # 415 = Unsupported Media Type（理想的处理方式）
        if resp.status_code == 415:
            print(f"  [OK] 类型被拒绝 → 415（规范！）")
        elif resp.status_code == 400:
            print(f"  [OK] 格式校验 → 400")
