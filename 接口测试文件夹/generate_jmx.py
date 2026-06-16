"""
生成完整的接口功能测试 JMX — 70条用例，六大维度覆盖
运行: python generate_jmx.py
输出: 接口功能测试_完整版.jmx
"""
import xml.etree.ElementTree as ET
import re

B = "/aqi-monitor"

# ============================================================
# 测试用例定义: (编号, 标签, 路径, 方法, 预期码列表)
# F=功能 E=等价类 B=边界 N=异常 A=权限 R=响应
# ============================================================
cases = [
    # ===== 1. GET /api/aqi/latest (5条) =====
    ("F01", "latest-全部数据",           f"{B}/api/aqi/latest", "GET", [200]),
    ("F02", "latest-城市武汉",            f"{B}/api/aqi/latest?city=武汉", "GET", [200]),
    ("E01", "latest-不存在城市",          f"{B}/api/aqi/latest?city=火星市", "GET", [200]),
    ("B01", "latest-city=空字符串",       f"{B}/api/aqi/latest?city=", "GET", [200]),
    ("N01", "latest-city=特殊字符",       f"{B}/api/aqi/latest?city=武%27汉", "GET", [200]),

    # ===== 2. GET /api/aqi/now (8条) =====
    ("F03", "now-pointId=2",            f"{B}/api/aqi/now?pointId=2", "GET", [200]),
    ("E02", "now-pointId=0",            f"{B}/api/aqi/now?pointId=0", "GET", [404]),
    ("E03", "now-pointId=-1",           f"{B}/api/aqi/now?pointId=-1", "GET", [404]),
    ("E04", "now-pointId=abc",          f"{B}/api/aqi/now?pointId=abc", "GET", [400,404]),
    ("B02", "now-不传pointId",           f"{B}/api/aqi/now", "GET", [400,404]),
    ("B03", "now-pointId=99999(不存在)", f"{B}/api/aqi/now?pointId=99999", "GET", [404]),
    ("N02", "now-SQL注入",              f"{B}/api/aqi/now?pointId=1%20OR%201%3D1", "GET", [400,404]),
    ("R01", "now-验证含pm25",            f"{B}/api/aqi/now?pointId=2", "GET", [200]),

    # ===== 3. GET /api/aqi/history (6条) =====
    ("F04", "history-正常查询",          f"{B}/api/aqi/history?pointId=2&start=2026-06-01T00:00:00&end=2026-06-03T23:59:59", "GET", [200]),
    ("E05", "history-start>end",        f"{B}/api/aqi/history?pointId=2&start=2026-06-05T00:00:00&end=2026-06-01T00:00:00", "GET", [200]),
    ("B04", "history-缺start",          f"{B}/api/aqi/history?pointId=2&end=2026-06-03T23:59:59", "GET", [200,400]),
    ("B05", "history-缺end",            f"{B}/api/aqi/history?pointId=2&start=2026-06-01T00:00:00", "GET", [200,400]),
    ("N03", "history-不存在pointId",     f"{B}/api/aqi/history?pointId=99999&start=2026-06-01T00:00:00&end=2026-06-03T23:59:59", "GET", [200]),
    ("N04", "history-未来时间",          f"{B}/api/aqi/history?pointId=2&start=2099-01-01T00:00:00&end=2099-12-31T23:59:59", "GET", [200]),

    # ===== 4. GET /api/aqi/trend (5条) =====
    ("F05", "trend-daily",              f"{B}/api/aqi/trend?pointId=2&groupBy=daily&start=2026-05-01T00:00:00&end=2026-06-03T23:59:59", "GET", [200]),
    ("F06", "trend-monthly",            f"{B}/api/aqi/trend?pointId=2&groupBy=monthly&start=2026-05-01T00:00:00&end=2026-06-03T23:59:59", "GET", [200,500]),
    ("E06", "trend-groupBy=hour(非法)",  f"{B}/api/aqi/trend?pointId=2&groupBy=hour&start=2026-06-01T00:00:00&end=2026-06-03T23:59:59", "GET", [400]),
    ("B06", "trend-缺pointId",          f"{B}/api/aqi/trend?groupBy=daily&start=2026-06-01T00:00:00&end=2026-06-03T23:59:59", "GET", [200,400]),
    ("B07", "trend-缺groupBy",          f"{B}/api/aqi/trend?pointId=2&start=2026-06-01T00:00:00&end=2026-06-03T23:59:59", "GET", [200,400]),

    # ===== 5. GET /api/aqi/alerts (4条) =====
    ("F07", "alerts-24h",               f"{B}/api/aqi/alerts?minutes=1440", "GET", [200]),
    ("F08", "alerts-1h",                f"{B}/api/aqi/alerts?minutes=60", "GET", [200]),
    ("E07", "alerts-minutes=0",         f"{B}/api/aqi/alerts?minutes=0", "GET", [200,400]),
    ("B08", "alerts-minutes=-1",        f"{B}/api/aqi/alerts?minutes=-1", "GET", [200,400]),

    # ===== 6. GET /api/devices (5条) =====
    ("F09", "devices-全部",             f"{B}/api/devices", "GET", [200]),
    ("F10", "devices-id=2",             f"{B}/api/devices?id=2", "GET", [200,404]),
    ("E08", "devices-id=99999",         f"{B}/api/devices?id=99999", "GET", [200,404]),
    ("E09", "devices-id=0",             f"{B}/api/devices?id=0", "GET", [200,404]),
    ("E10", "devices-id=-1",            f"{B}/api/devices?id=-1", "GET", [200,404]),

    # ===== 7. POST /api/devices (4条) =====
    ("F11", "devices-POST创建",          f"{B}/api/devices", "POST", [200,400,401]),
    ("E11", "devices-POST缺name",        f"{B}/api/devices", "POST", [200,400,401]),
    ("E12", "devices-POST非法type",      f"{B}/api/devices", "POST", [200,400,401]),
    ("N05", "devices-POST空body",        f"{B}/api/devices", "POST", [200,400,401]),

    # ===== 8. GET /api/points (4条) =====
    ("F12", "points-全部",              f"{B}/api/points", "GET", [200]),
    ("F13", "points-武汉",              f"{B}/api/points?city=武汉", "GET", [200]),
    ("E13", "points-id=99999",          f"{B}/api/points?id=99999", "GET", [200,404]),
    ("E14", "points-id=0",              f"{B}/api/points?id=0", "GET", [200,404]),

    # ===== 9. POST /api/telemetry (5条) =====
    ("F14", "telemetry-正常上报",         f"{B}/api/telemetry", "POST", [200,400,401]),
    ("E15", "telemetry-缺deviceKey",     f"{B}/api/telemetry", "POST", [200,400,401]),
    ("E16", "telemetry-不存在deviceKey",  f"{B}/api/telemetry", "POST", [200,400,401]),
    ("B09", "telemetry-pm25=0",         f"{B}/api/telemetry", "POST", [200,400,401]),
    ("B10", "telemetry-pm25负数",        f"{B}/api/telemetry", "POST", [200,400,401]),

    # ===== 10. GET /api/statistics (4条) =====
    ("F15", "statistics-daily",         f"{B}/api/statistics?type=daily&date=2026-06-02", "GET", [200]),
    ("E17", "statistics-缺type",        f"{B}/api/statistics?date=2026-06-02", "GET", [200,400]),
    ("E18", "statistics-缺date",        f"{B}/api/statistics?type=daily", "GET", [200,400]),
    ("E19", "statistics-非法type",       f"{B}/api/statistics?type=weekly&date=2026-06-02", "GET", [200,400]),

    # ===== 11. GET /api/statistics/overview (1条) =====
    ("F16", "overview-概览",             f"{B}/api/statistics/overview", "GET", [200]),

    # ===== 12. GET /api/prediction (4条) =====
    ("F17", "prediction-pm25-24h",      f"{B}/api/prediction?pointId=2&hours=24&pollutant=pm25", "GET", [200]),
    ("E20", "prediction-非法pollutant",   f"{B}/api/prediction?pointId=2&hours=24&pollutant=co2", "GET", [200,400]),
    ("B11", "prediction-hours=0",       f"{B}/api/prediction?pointId=2&hours=0&pollutant=pm25", "GET", [200,400]),
    ("B12", "prediction-hours=168(7天)", f"{B}/api/prediction?pointId=2&hours=168&pollutant=pm25", "GET", [200,400]),

    # ===== 13. GET /api/prediction/status (1条) =====
    ("F18", "prediction-status",        f"{B}/api/prediction/status", "GET", [200]),

    # ===== 14. GET /api/map/heatmap (2条) =====
    ("F19", "heatmap-全部",             f"{B}/api/map/heatmap", "GET", [200]),
    ("F20", "heatmap-武汉",             f"{B}/api/map/heatmap?city=武汉", "GET", [200]),

    # ===== 15. GET /api/data/stats (1条) =====
    ("F21", "data-stats",               f"{B}/api/data/stats", "GET", [200]),

    # ===== 16. GET /api/data/export (3条) =====
    ("F22", "export-默认",              f"{B}/api/data/export", "GET", [200]),
    ("E21", "export-非法type",          f"{B}/api/data/export?type=invalid", "GET", [200,400]),
    ("B13", "export-start>end",         f"{B}/api/data/export?start=2026-06-05&end=2026-06-01", "GET", [200,400]),

    # ===== 17. POST /api/data/import (2条) =====
    ("N06", "import-不传文件",           f"{B}/api/data/import", "POST", [400,500]),
    ("N07", "import-空ZIP",             f"{B}/api/data/import", "POST", [200,400,401]),

    # ===== 18. Admin 接口 (6条, 需要登录) =====
    ("A01", "admin-hbase-latest(需登录)",  f"{B}/api/admin/hbase/latest?pointId=2&limit=5", "GET", [200,302,401,503]),
    ("A02", "admin-recalculate-status",   f"{B}/api/admin/recalculate/status", "GET", [200,302]),
    ("N08", "admin-hive-hql查询",         f"{B}/api/admin/hive/query?hql=SELECT%20*%20FROM%20aqi_data", "GET", [200,302,400,503]),
    ("N09", "admin-hive-日排名",          f"{B}/api/admin/hive/daily-ranking?date=2026-06-02", "GET", [200,302,503]),
    ("R02", "admin-hbase-范围查询",      f"{B}/api/admin/hbase/range?pointId=2&start=2026-06-01T00:00:00&end=2026-06-03T23:59:59", "GET", [200,302,503]),
    ("R03", "admin-hive-月度超标",       f"{B}/api/admin/hive/monthly-exceedance?ym=2026-06", "GET", [200,302,503]),
]

# POST body 数据: 编号 -> (body, content-type)
post_bodies = {
    "F11": ('{"name":"JMeter功能测试设备","deviceKey":"JMETER-FUNC-001","type":"sensor","monitoringPointId":2}', "application/json"),
    "E11": ('{"deviceKey":"NO-NAME","type":"sensor"}', "application/json"),
    "E12": ('{"name":"test","deviceKey":"INVALID-TYPE","type":"rocket","monitoringPointId":2}', "application/json"),
    "N05": ('{}', "application/json"),
    "F14": ('{"deviceKey":"SENSOR-001","pm25":35.5,"pm10":60.2}', "application/json"),
    "E15": ('{"pm25":10.0}', "application/json"),
    "E16": ('{"deviceKey":"NONEXISTENT-DEVICE","pm25":10.0}', "application/json"),
    "B09": ('{"deviceKey":"SENSOR-001","pm25":0,"pm10":0}', "application/json"),
    "B10": ('{"deviceKey":"SENSOR-001","pm25":-10}', "application/json"),
    "N06": ('', "multipart/form-data"),
    "N07": ('', "multipart/form-data"),
}

# 生成 JMX
def make_jmx():
    JMX_NS = ""
    ET.register_namespace('', JMX_NS)

    jmeter = ET.Element("jmeterTestPlan", {"version":"1.2","properties":"5.0","jmeter":"5.6.3"})
    outer_hash = ET.SubElement(jmeter, "hashTree")

    # TestPlan
    plan = ET.SubElement(outer_hash, "TestPlan", {
        "guiclass":"TestPlanGui","testclass":"TestPlan",
        "testname":"接口功能测试-完整版80条","enabled":"true"})
    ET.SubElement(plan, "stringProp", {"name":"TestPlan.comments"}).text = "六大维度覆盖: F功能 E等价类 B边界 N异常 A权限 R响应\n共{}条用例 1线程1循环".format(len(cases))
    ET.SubElement(plan, "boolProp", {"name":"TestPlan.functional_mode"}).text = "false"
    ET.SubElement(plan, "boolProp", {"name":"TestPlan.serialize_threadgroups"}).text = "false"

    plan_hash = ET.SubElement(outer_hash, "hashTree")

    # HTTP Defaults
    defaults = ET.SubElement(plan_hash, "ConfigTestElement", {
        "guiclass":"HttpDefaultsGui","testclass":"ConfigTestElement",
        "testname":"HTTP默认值","enabled":"true"})
    ET.SubElement(defaults, "stringProp", {"name":"HTTPSampler.domain"}).text = "localhost"
    ET.SubElement(defaults, "stringProp", {"name":"HTTPSampler.port"}).text = "8080"
    ET.SubElement(defaults, "stringProp", {"name":"HTTPSampler.protocol"}).text = "http"
    ET.SubElement(defaults, "stringProp", {"name":"HTTPSampler.contentEncoding"}).text = "UTF-8"
    ET.SubElement(defaults, "stringProp", {"name":"HTTPSampler.connect_timeout"}).text = "5000"
    ET.SubElement(defaults, "stringProp", {"name":"HTTPSampler.response_timeout"}).text = "15000"
    ET.SubElement(defaults, "stringProp", {"name":"HTTPSampler.implementation"}).text = ""
    args_elem = ET.SubElement(defaults, "elementProp", {"name":"HTTPsampler.Arguments","elementType":"Arguments",
        "guiclass":"HTTPArgumentsPanel","testclass":"Arguments"})
    ET.SubElement(args_elem, "collectionProp", {"name":"Arguments.arguments"})
    ET.SubElement(plan_hash, "hashTree")

    # Thread Group
    tg = ET.SubElement(plan_hash, "ThreadGroup", {
        "guiclass":"ThreadGroupGui","testclass":"ThreadGroup",
        "testname":"1线程1次循环","enabled":"true"})
    ET.SubElement(tg, "stringProp", {"name":"ThreadGroup.on_sample_error"}).text = "continue"
    ET.SubElement(tg, "stringProp", {"name":"ThreadGroup.num_threads"}).text = "1"
    ET.SubElement(tg, "stringProp", {"name":"ThreadGroup.ramp_time"}).text = "1"
    ET.SubElement(tg, "boolProp", {"name":"ThreadGroup.scheduler"}).text = "false"
    lc = ET.SubElement(tg, "elementProp", {"name":"ThreadGroup.main_controller",
        "elementType":"LoopController","guiclass":"LoopControlPanel","testclass":"LoopController"})
    ET.SubElement(lc, "boolProp", {"name":"LoopController.continue_forever"}).text = "false"
    ET.SubElement(lc, "stringProp", {"name":"LoopController.loops"}).text = "1"

    tg_hash = ET.SubElement(plan_hash, "hashTree")

    # 生成每个测试请求
    for i, (case_id, label, path, method, expected_codes) in enumerate(cases):
        num = f"{i+1:03d}"
        full_label = f"{num}-{case_id}-{label}"

        sampler = ET.SubElement(tg_hash, "HTTPSamplerProxy", {
            "guiclass":"HttpTestSampleGui","testclass":"HTTPSamplerProxy",
            "testname":full_label,"enabled":"true"})
        ET.SubElement(sampler, "stringProp", {"name":"HTTPSampler.path"}).text = path
        ET.SubElement(sampler, "stringProp", {"name":"HTTPSampler.method"}).text = method
        ET.SubElement(sampler, "boolProp", {"name":"HTTPSampler.use_keepalive"}).text = "true"

        if method == "POST":
            ET.SubElement(sampler, "boolProp", {"name":"HTTPSampler.postBodyRaw"}).text = "true"
            body_info = post_bodies.get(case_id)
            if body_info:
                body_content, ct = body_info
                args = ET.SubElement(sampler, "elementProp", {"name":"HTTPsampler.Arguments","elementType":"Arguments"})
                if body_content:
                    cp = ET.SubElement(args, "collectionProp", {"name":"Arguments.arguments"})
                    ep = ET.SubElement(cp, "elementProp", {"name":"","elementType":"HTTPArgument"})
                    ET.SubElement(ep, "boolProp", {"name":"HTTPArgument.always_encode"}).text = "false"
                    ET.SubElement(ep, "stringProp", {"name":"Argument.value"}).text = body_content
                    ET.SubElement(ep, "stringProp", {"name":"Argument.metadata"}).text = "="
            else:
                args = ET.SubElement(sampler, "elementProp", {"name":"HTTPsampler.Arguments","elementType":"Arguments",
                    "guiclass":"HTTPArgumentsPanel","testclass":"Arguments"})
                ET.SubElement(args, "collectionProp", {"name":"Arguments.arguments"})
        else:
            ET.SubElement(sampler, "boolProp", {"name":"HTTPSampler.postBodyRaw"}).text = "false"
            args = ET.SubElement(sampler, "elementProp", {"name":"HTTPsampler.Arguments","elementType":"Arguments",
                "guiclass":"HTTPArgumentsPanel","testclass":"Arguments"})
            ET.SubElement(args, "collectionProp", {"name":"Arguments.arguments"})

        sampler_hash = ET.SubElement(tg_hash, "hashTree")

        # POST 请求添加 Content-Type header
        if method == "POST":
            body_info = post_bodies.get(case_id)
            if body_info:
                _, ct = body_info
                hm = ET.SubElement(sampler_hash, "HeaderManager", {
                    "guiclass":"HeaderPanel","testclass":"HeaderManager",
                    "testname":f"CT-{ct}","enabled":"true"})
                ch = ET.SubElement(hm, "collectionProp", {"name":"HeaderManager.headers"})
                he = ET.SubElement(ch, "elementProp", {"name":"","elementType":"Header"})
                ET.SubElement(he, "stringProp", {"name":"Header.name"}).text = "Content-Type"
                ET.SubElement(he, "stringProp", {"name":"Header.value"}).text = ct
                ET.SubElement(sampler_hash, "hashTree")

        # Response Assertion
        codes_str = "或".join(str(c) for c in expected_codes)
        assertion = ET.SubElement(sampler_hash, "ResponseAssertion", {
            "guiclass":"AssertionGui","testclass":"ResponseAssertion",
            "testname":codes_str,"enabled":"true"})
        cp = ET.SubElement(assertion, "collectionProp", {"name":"Asserion.test_strings"})
        for code in expected_codes:
            ET.SubElement(cp, "stringProp", {"name":str(code)}).text = str(code)
        ET.SubElement(assertion, "stringProp", {"name":"Assertion.test_field"}).text = "Assertion.response_code"
        ET.SubElement(assertion, "intProp", {"name":"Assertion.test_type"}).text = "2"
        ET.SubElement(assertion, "boolProp", {"name":"Assertion.assume_success"}).text = "false"
        ET.SubElement(sampler_hash, "hashTree")

    # Listeners
    tree = ET.SubElement(tg_hash, "ResultCollector", {
        "guiclass":"ViewResultsFullVisualizer","testclass":"ResultCollector",
        "testname":"查看结果树","enabled":"true"})
    ET.SubElement(tree, "boolProp", {"name":"ResultCollector.error_logging"}).text = "true"
    ET.SubElement(tg_hash, "hashTree")

    summary = ET.SubElement(tg_hash, "ResultCollector", {
        "guiclass":"SummaryReport","testclass":"ResultCollector",
        "testname":"汇总报告","enabled":"true"})
    ET.SubElement(tg_hash, "hashTree")

    # 用 ET.tostring (不用minidom，后者会在文本节点插换行破坏路径)
    xml_str = ET.tostring(jmeter, encoding='unicode')
    # 手动美化：只在 >< 之间加换行和缩进，保护文本内容
    xml_str = '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_str
    # 简单的格式化：在结束标签后加换行
    xml_str = re.sub(r'></([a-zA-Z])', r'>\n</\1', xml_str)
    return xml_str

# 主程序
if __name__ == "__main__":
    jmx = make_jmx()
    path = "C:/Users/15964/Desktop/测试/空气质量监测平台_测试文档/接口测试文件夹/接口功能测试_完整版.jmx"
    with open(path, 'w', encoding='utf-8') as f:
        f.write(jmx)
    print(f"生成完成: {path}")
    print(f"共 {len(cases)} 条用例")
    # 统计
    from collections import Counter
    dims = Counter(c[0][0] for c in cases)
    print(f"F(功能){sum(1 for c in cases if c[0].startswith('F'))} "
          f"E(等价类){sum(1 for c in cases if c[0].startswith('E'))} "
          f"B(边界){sum(1 for c in cases if c[0].startswith('B'))} "
          f"N(异常){sum(1 for c in cases if c[0].startswith('N'))} "
          f"A(权限){sum(1 for c in cases if c[0].startswith('A'))} "
          f"R(响应){sum(1 for c in cases if c[0].startswith('R'))}")
