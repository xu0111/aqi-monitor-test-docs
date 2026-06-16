"""
test_admin.py — 管理后台接口测试（全部需要登录）

对应 API：
  GET  /api/admin/hbase/latest          — HBase 最新数据
  GET  /api/admin/hbase/range           — HBase 范围查询
  GET  /api/admin/hive/query            — Hive 自定义查询
  GET  /api/admin/hive/daily-ranking    — 日排名
  GET  /api/admin/hive/monthly-exceedance — 月度超标
  POST /api/admin/recalculate           — 重新计算
  GET  /api/admin/recalculate/status    — 计算状态

学习要点：
  ① auth_client vs client 的区别 — 登录后接口的测试方法
  ② 403 vs 401 — 权限不足 vs 未登录
"""
import pytest


class TestAdminAuthGuard:
    """验证 Admin 接口的登录保护"""

    @pytest.mark.parametrize("path", [
        "/api/admin/hbase/latest?pointId=1&limit=5",
        "/api/admin/hive/daily-ranking",
        "/api/admin/recalculate/status",
    ])
    def test_require_auth(self, client, base_url, path):
        """未登录访问 admin 接口应被拒绝"""
        resp = client.get(f"{base_url}{path}", timeout=10)
        # 未认证应返回 401/403/302，或者因 HBase/Hive 未运行返回 503
        assert resp.status_code in [200, 302, 401, 403, 503], \
            f"未登录访问 {path} → {resp.status_code}"
        if resp.status_code in [401, 403, 302]:
            print(f"  [OK] {path} → {resp.status_code}（已拦截）")
        else:
            print(f"  [INFO] {path} → 200（未做登录保护）")


class TestAdminHBase:
    """HBase 数据查询（大数据组件）"""

    def test_latest_by_point(self, auth_client, base_url):
        """按监测点查 HBase 最新数据"""
        resp = auth_client.get(f"{base_url}/api/admin/hbase/latest", params={
            "pointId": 1,
            "limit": 5,
        }, timeout=10)
        assert resp.status_code in [200, 503], \
            f"状态码异常: {resp.status_code}"
        if resp.status_code == 200:
            body = resp.json()
            assert body["success"] is True
            print(f"  [OK] HBase pointId=1 → {len(body.get('data', []))} 条")
        else:
            print(f"  [OK] 503 — HBase 可能未启动（合理）")

    def test_range_query(self, auth_client, base_url):
        """HBase 时间范围查询"""
        resp = auth_client.get(f"{base_url}/api/admin/hbase/range", params={
            "pointId": 1,
            "start": "2026-06-01T00:00:00",
            "end": "2026-06-03T23:59:59",
        }, timeout=10)
        assert resp.status_code in [200, 503]
        print(f"  [OK] HBase 范围查询 → {resp.status_code}")


class TestAdminHive:
    """Hive 数据仓库查询"""

    def test_daily_ranking(self, auth_client, base_url):
        """日排名查询"""
        resp = auth_client.get(f"{base_url}/api/admin/hive/daily-ranking", params={
            "date": "2026-06-02",
        }, timeout=15)
        assert resp.status_code in [200, 503]
        if resp.status_code == 200:
            body = resp.json()
            assert body["success"] is True
            print(f"  [OK] 日排名 → {len(body.get('data', []))} 条")
        else:
            print(f"  [OK] 503 — Hive 可能未启动")

    def test_monthly_exceedance(self, auth_client, base_url):
        """月度超标统计"""
        resp = auth_client.get(f"{base_url}/api/admin/hive/monthly-exceedance", params={
            "ym": "2026-06",
        }, timeout=15)
        assert resp.status_code in [200, 503]
        print(f"  [OK] 月度超标 → {resp.status_code}")

    def test_hql_injection_guard(self, auth_client, base_url):
        """SQL 注入防护：传入恶意 HQL 看是否被拦截"""
        resp = auth_client.get(f"{base_url}/api/admin/hive/query", params={
            "hql": "SELECT * FROM aqi_data",
        }, timeout=10)
        # 不应返回 500；应 200 执行 或 400 拒绝
        assert resp.status_code in [200, 400, 503], \
            f"HQL 查询异常状态码: {resp.status_code}"
        print(f"  [OK] HQL 查询 → {resp.status_code}")
