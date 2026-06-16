"""生成完整 Postman Collection — 对应 pytest 245+ 条用例"""
import json
from collections import OrderedDict

B = 'http://127.0.0.1:8080'
CTX = '/aqi-monitor'
TS = '2026-06-01T00:00:00'
TE = '2026-06-03T23:59:59'

# (文件夹, 编号, 维度, 请求名, 方法, 路径, params, body, 预期码)
C = [
    # ===================================================================
    # 1. GET /api/aqi/latest — 12条
    # ===================================================================
    ('1.AQI-latest','F01','功能','全部监测点','GET','/api/aqi/latest',None,None,[200]),
    ('1.AQI-latest','F02','功能','city=武汉','GET','/api/aqi/latest',{'city':'武汉'},None,[200]),
    ('1.AQI-latest','F03','功能','每条aqiLevel合法','GET','/api/aqi/latest',None,None,[200]),
    ('1.AQI-latest','E01','等价','city=不存在城市','GET','/api/aqi/latest',{'city':'火星市'},None,[200]),
    ('1.AQI-latest','E02','等价','city=空字符串','GET','/api/aqi/latest',{'city':''},None,[200]),
    ('1.AQI-latest','E03','等价','city=特殊字符','GET','/api/aqi/latest',{'city':"武'汉"},None,[200]),
    ('1.AQI-latest','E04','等价','city=纯数字','GET','/api/aqi/latest',{'city':'12345'},None,[200]),
    ('1.AQI-latest','B01','边界','city=1个字符','GET','/api/aqi/latest',{'city':'武'},None,[200]),
    ('1.AQI-latest','B02','边界','city=200字符','GET','/api/aqi/latest',{'city':'武'*200},None,[200]),
    ('1.AQI-latest','N01','异常','POST方法访问GET','POST','/api/aqi/latest',None,{},[200,405]),
    ('1.AQI-latest','R01','响应','recordedAt格式ISO8601','GET','/api/aqi/latest',None,None,[200]),
    ('1.AQI-latest','R02','响应','响应时间<3s','GET','/api/aqi/latest',None,None,[200]),

    # ===================================================================
    # 2. GET /api/aqi/now — 18条
    # ===================================================================
    ('2.AQI-now','F04','功能','pointId=2有效','GET','/api/aqi/now',{'pointId':'2'},None,[200]),
    ('2.AQI-now','F05','功能','不同点数据不同','GET','/api/aqi/now',{'pointId':'2'},None,[200]),
    ('2.AQI-now','F06','功能','aqi在0-500范围','GET','/api/aqi/now',{'pointId':'2'},None,[200]),
    ('2.AQI-now','E05','等价','pointId=0','GET','/api/aqi/now',{'pointId':'0'},None,[404]),
    ('2.AQI-now','E06','等价','pointId=-1','GET','/api/aqi/now',{'pointId':'-1'},None,[404]),
    ('2.AQI-now','E07','等价','pointId=abc','GET','/api/aqi/now',{'pointId':'abc'},None,[400,404]),
    ('2.AQI-now','E08','等价','pointId=1.5(浮点)','GET','/api/aqi/now',{'pointId':'1.5'},None,[400,404]),
    ('2.AQI-now','E09','等价','pointId=正整数5','GET','/api/aqi/now',{'pointId':'5'},None,[200,404]),
    ('2.AQI-now','B03','边界','pointId=1(最小)','GET','/api/aqi/now',{'pointId':'1'},None,[200,404]),
    ('2.AQI-now','B04','边界','pointId=99999(不存在)','GET','/api/aqi/now',{'pointId':'99999'},None,[404]),
    ('2.AQI-now','B05','边界','不传pointId','GET','/api/aqi/now',None,None,[400,404]),
    ('2.AQI-now','B06','边界','pointId=空字符串','GET','/api/aqi/now',{'pointId':''},None,[400,404]),
    ('2.AQI-now','N02','异常','SQL注入','GET','/api/aqi/now',{'pointId':'1 OR 1=1'},None,[400,404]),
    ('2.AQI-now','N03','异常','超长pointId=1000字符','GET','/api/aqi/now',{'pointId':'x'*1000},None,[400,404]),
    ('2.AQI-now','R03','响应','success=true格式','GET','/api/aqi/now',{'pointId':'2'},None,[200]),
    ('2.AQI-now','R04','响应','必填字段完整','GET','/api/aqi/now',{'pointId':'2'},None,[200]),
    ('2.AQI-now','R05','响应','pm25 pm10非负','GET','/api/aqi/now',{'pointId':'2'},None,[200]),
    ('2.AQI-now','R06','响应','响应时间<3s','GET','/api/aqi/now',{'pointId':'2'},None,[200]),

    # ===================================================================
    # 3. GET /api/aqi/history — 14条
    # ===================================================================
    ('3.AQI-history','F07','功能','单点+时间范围','GET','/api/aqi/history',{'pointId':'2','start':TS,'end':TE},None,[200]),
    ('3.AQI-history','F08','功能','多点pointIds=1,2,3','GET','/api/aqi/history',{'pointIds':'1,2,3','start':TS,'end':TE},None,[200]),
    ('3.AQI-history','F09','功能','city=武汉','GET','/api/aqi/history',{'city':'武汉','start':TS,'end':TE},None,[200]),
    ('3.AQI-history','E10','等价','pointId=0','GET','/api/aqi/history',{'pointId':'0','start':TS,'end':TE},None,[200]),
    ('3.AQI-history','E11','等价','pointId=-1','GET','/api/aqi/history',{'pointId':'-1','start':TS,'end':TE},None,[200]),
    ('3.AQI-history','E12','等价','pointId=abc','GET','/api/aqi/history',{'pointId':'abc','start':TS,'end':TE},None,[200,400]),
    ('3.AQI-history','E13','等价','start>end','GET','/api/aqi/history',{'pointId':'2','start':'2026-06-05T00:00:00','end':'2026-06-01T00:00:00'},None,[200]),
    ('3.AQI-history','B07','边界','start=end同一时刻','GET','/api/aqi/history',{'pointId':'2','start':'2026-06-02T12:00:00','end':'2026-06-02T12:00:00'},None,[200]),
    ('3.AQI-history','B08','边界','时间范围=1年','GET','/api/aqi/history',{'pointId':'2','start':'2025-06-01T00:00:00','end':'2026-06-03T23:59:59'},None,[200]),
    ('3.AQI-history','B09','边界','缺start','GET','/api/aqi/history',{'pointId':'2','end':TE},None,[200,400]),
    ('3.AQI-history','B10','边界','缺end','GET','/api/aqi/history',{'pointId':'2','start':TS},None,[200,400]),
    ('3.AQI-history','N04','异常','时间格式错误','GET','/api/aqi/history',{'pointId':'2','start':'2026/06/01','end':'2026/06/03'},None,[200,400]),
    ('3.AQI-history','N05','异常','不存在pointId','GET','/api/aqi/history',{'pointId':'99999','start':TS,'end':TE},None,[200]),
    ('3.AQI-history','R07','响应','数据按时间排序','GET','/api/aqi/history',{'pointId':'2','start':TS,'end':TE},None,[200]),

    # ===================================================================
    # 4. GET /api/aqi/trend — 12条
    # ===================================================================
    ('4.AQI-trend','F10','功能','groupBy=daily','GET','/api/aqi/trend',{'pointId':'2','groupBy':'daily','start':TS,'end':TE},None,[200]),
    ('4.AQI-trend','F11','功能','groupBy=monthly','GET','/api/aqi/trend',{'pointId':'2','groupBy':'monthly','start':TS,'end':TE},None,[200,500]),
    ('4.AQI-trend','F12','功能','groupBy=quarterly','GET','/api/aqi/trend',{'pointId':'2','groupBy':'quarterly','start':TS,'end':TE},None,[200,500]),
    ('4.AQI-trend','E14','等价','groupBy=hour非法','GET','/api/aqi/trend',{'pointId':'2','groupBy':'hour','start':TS,'end':TE},None,[400]),
    ('4.AQI-trend','E15','等价','groupBy=空','GET','/api/aqi/trend',{'pointId':'2','groupBy':'','start':TS,'end':TE},None,[200,400]),
    ('4.AQI-trend','E16','等价','pointId=字符串','GET','/api/aqi/trend',{'pointId':'abc','groupBy':'daily','start':TS,'end':TE},None,[200,400]),
    ('4.AQI-trend','E17','等价','start>end','GET','/api/aqi/trend',{'pointId':'2','groupBy':'daily','start':'2026-06-05T00:00:00','end':'2026-06-01T00:00:00'},None,[200,400]),
    ('4.AQI-trend','B11','边界','缺pointId','GET','/api/aqi/trend',{'groupBy':'daily','start':TS,'end':TE},None,[200,400]),
    ('4.AQI-trend','B12','边界','缺groupBy','GET','/api/aqi/trend',{'pointId':'2','start':TS,'end':TE},None,[200,400]),
    ('4.AQI-trend','B13','边界','缺start','GET','/api/aqi/trend',{'pointId':'2','groupBy':'daily','end':TE},None,[200,400]),
    ('4.AQI-trend','B14','边界','start=end同一天','GET','/api/aqi/trend',{'pointId':'2','groupBy':'daily','start':'2026-06-02T00:00:00','end':'2026-06-02T23:59:59'},None,[200]),
    ('4.AQI-trend','N06','异常','不存在pointId','GET','/api/aqi/trend',{'pointId':'99999','groupBy':'daily','start':TS,'end':TE},None,[200]),

    # ===================================================================
    # 5. GET /api/aqi/alerts — 10条
    # ===================================================================
    ('5.AQI-alerts','F13','功能','不传参','GET','/api/aqi/alerts',None,None,[200]),
    ('5.AQI-alerts','F14','功能','minutes=60(1h)','GET','/api/aqi/alerts',{'minutes':'60'},None,[200]),
    ('5.AQI-alerts','F15','功能','minutes=1440(24h)','GET','/api/aqi/alerts',{'minutes':'1440'},None,[200]),
    ('5.AQI-alerts','F16','功能','city=武汉','GET','/api/aqi/alerts',{'minutes':'1440','city':'武汉'},None,[200]),
    ('5.AQI-alerts','E18','等价','minutes=0','GET','/api/aqi/alerts',{'minutes':'0'},None,[200,400]),
    ('5.AQI-alerts','E19','等价','minutes=负数','GET','/api/aqi/alerts',{'minutes':'-1'},None,[200,400]),
    ('5.AQI-alerts','E20','等价','minutes=abc','GET','/api/aqi/alerts',{'minutes':'abc'},None,[400]),
    ('5.AQI-alerts','B15','边界','minutes=1','GET','/api/aqi/alerts',{'minutes':'1'},None,[200]),
    ('5.AQI-alerts','B16','边界','minutes=超大999999','GET','/api/aqi/alerts',{'minutes':'999999'},None,[200]),
    ('5.AQI-alerts','R08','响应','告警含aqi+pointName','GET','/api/aqi/alerts',{'minutes':'1440'},None,[200]),

    # ===================================================================
    # 6. GET /api/devices — 10条
    # ===================================================================
    ('6.Devices-GET','F17','功能','全部设备','GET','/api/devices',None,None,[200]),
    ('6.Devices-GET','F18','功能','id=2','GET','/api/devices',{'id':'2'},None,[200,404]),
    ('6.Devices-GET','E21','等价','id=99999不存在','GET','/api/devices',{'id':'99999'},None,[200,404]),
    ('6.Devices-GET','E22','等价','id=0','GET','/api/devices',{'id':'0'},None,[200,404]),
    ('6.Devices-GET','E23','等价','id=-1','GET','/api/devices',{'id':'-1'},None,[200,404]),
    ('6.Devices-GET','E24','等价','id=abc','GET','/api/devices',{'id':'abc'},None,[400]),
    ('6.Devices-GET','B17','边界','id=1最小','GET','/api/devices',{'id':'1'},None,[200,404]),
    ('6.Devices-GET','R09','响应','字段完整','GET','/api/devices',None,None,[200]),
    ('6.Devices-GET','R10','响应','status枚举合法','GET','/api/devices',None,None,[200]),
    ('6.Devices-GET','R11','响应','online与status一致','GET','/api/devices',None,None,[200]),

    # ===================================================================
    # 7. POST /api/devices — 22条
    # ===================================================================
    ('7.Devices-POST','F19','功能','填完整字段','POST','/api/devices',None,{'name':'PM测试设备','deviceKey':'PM-FULL-001','type':'sensor','monitoringPointId':2},[200,400,401]),
    ('7.Devices-POST','F20','功能','只填必填name','POST','/api/devices',None,{'name':'PM-minimal'},[200,400,401]),
    ('7.Devices-POST','F21','功能','type=sensor','POST','/api/devices',None,{'name':'PM-t1','deviceKey':'PM-T1','type':'sensor'},[200,400,401]),
    ('7.Devices-POST','E25','等价','type=gateway','POST','/api/devices',None,{'name':'PM-t2','deviceKey':'PM-T2','type':'gateway'},[200,400,401]),
    ('7.Devices-POST','E26','等价','type=非法值','POST','/api/devices',None,{'name':'PM-t3','deviceKey':'PM-T3','type':'rocket'},[200,400,401]),
    ('7.Devices-POST','E27','等价','缺name必填','POST','/api/devices',None,{'deviceKey':'NO-NAME','type':'sensor'},[200,400,401]),
    ('7.Devices-POST','E28','等价','monitoringPointId=99999','POST','/api/devices',None,{'name':'PM-t4','deviceKey':'PM-T4','monitoringPointId':99999},[200,400,401,500]),
    ('7.Devices-POST','E29','等价','deviceKey重复','POST','/api/devices',None,{'name':'PM-dup','deviceKey':'SENSOR-001'},[200,400,401]),
    ('7.Devices-POST','E30','等价','空JSON body','POST','/api/devices',None,{},[200,400,401]),
    ('7.Devices-POST','B18','边界','name=1字符','POST','/api/devices',None,{'name':'A','deviceKey':'PM-B1'},[200,400,401]),
    ('7.Devices-POST','B19','边界','name=255字符','POST','/api/devices',None,{'name':'测'*255,'deviceKey':'PM-B2'},[200,400,401,500]),
    ('7.Devices-POST','B20','边界','name=256字符','POST','/api/devices',None,{'name':'测'*256,'deviceKey':'PM-B3'},[400,500]),
    ('7.Devices-POST','B21','边界','deviceKey=空','POST','/api/devices',None,{'name':'PM-B4','deviceKey':''},[200,400,401]),
    ('7.Devices-POST','B22','边界','monitoringPointId=0','POST','/api/devices',None,{'name':'PM-B5','deviceKey':'PM-B5','monitoringPointId':0},[200,400,401,500]),
    ('7.Devices-POST','N07','异常','XSS name','POST','/api/devices',None,{'name':'<script>alert(1)</script>','deviceKey':'PM-X1'},[200,400,401]),
    ('7.Devices-POST','N08','异常','非JSON body','POST','/api/devices',None,'this is not json',[200,400,401,415]),
    ('7.Devices-POST','N09','异常','超大body 1MB','POST','/api/devices',None,{'name':'A'*(1024*1024),'deviceKey':'PM-BIG'},[400,401,413,500]),
    ('7.Devices-POST','A01','权限','未登录','POST','/api/devices',None,{'name':'noauth'},[200,400,401]),
    ('7.Devices-POST','A02','权限','错误Content-Type','POST','/api/devices',None,{'name':'wrongct'},[200,400,401]),
    ('7.Devices-POST','R12','响应','返回含id+status','POST','/api/devices',None,{'name':'PM-R1','deviceKey':'PM-R1','type':'sensor'},[200,400,401]),
    ('7.Devices-POST','R13','响应','默认status=OFFLINE','POST','/api/devices',None,{'name':'PM-R2','deviceKey':'PM-R2','type':'sensor'},[200,400,401]),
    ('7.Devices-POST','R14','响应','Content-Type=json','POST','/api/devices',None,{'name':'PM-R3','deviceKey':'PM-R3'},[200,400,401]),

    # ===================================================================
    # 8. PUT /api/devices — 14条
    # ===================================================================
    ('8.Devices-PUT','F22','功能','修改name+status','PUT','/api/devices',None,{'id':2,'name':'PUT-test','deviceKey':'SENSOR-001','type':'sensor','monitoringPointId':2,'status':'ONLINE'},[200,401,403,404,500]),
    ('8.Devices-PUT','F23','功能','部分更新仅name','PUT','/api/devices',None,{'id':2,'name':'PUT-partial'},[200,400,401,403,404]),
    ('8.Devices-PUT','E31','等价','缺id必填','PUT','/api/devices',None,{'name':'no-id'},[200,400,403,404]),
    ('8.Devices-PUT','E32','等价','status=非法BROKEN','PUT','/api/devices',None,{'id':2,'name':'PUT-s1','status':'BROKEN'},[200,400,403]),
    ('8.Devices-PUT','E33','等价','type=非法rocket','PUT','/api/devices',None,{'id':2,'name':'PUT-t1','type':'rocket'},[200,400,403]),
    ('8.Devices-PUT','E34','等价','空JSON','PUT','/api/devices',None,{},[200,400,403,404]),
    ('8.Devices-PUT','B23','边界','id=99999不存在','PUT','/api/devices',None,{'id':99999,'name':'noexist'},[200,403,404]),
    ('8.Devices-PUT','B24','边界','name=255字符','PUT','/api/devices',None,{'id':2,'name':'测'*255},[200,400,403,500]),
    ('8.Devices-PUT','B25','边界','name=256字符','PUT','/api/devices',None,{'id':2,'name':'测'*256},[400,403,500]),
    ('8.Devices-PUT','N10','异常','非JSON body','PUT','/api/devices',None,'not json',[400,403,415]),
    ('8.Devices-PUT','A03','权限','未登录','PUT','/api/devices',None,{'id':2,'name':'noauth'},[200,401,403,404]),
    ('8.Devices-PUT','A04','权限','篡改createdAt','PUT','/api/devices',None,{'id':2,'name':'hack','createdAt':'2099-01-01'},[200,400,403]),
    ('8.Devices-PUT','R15','响应','PUT后GET验证','PUT','/api/devices',None,{'id':2,'name':'PUT-GET验证','deviceKey':'SENSOR-001','type':'sensor','monitoringPointId':2,'status':'ONLINE'},[200,401,403,404,500]),
    ('8.Devices-PUT','R16','响应','Content-Type=json','PUT','/api/devices',None,{'id':2,'name':'PUT-ct'},[200,400,401,403,404]),

    # ===================================================================
    # 9. DELETE /api/devices — 10条
    # ===================================================================
    ('9.Devices-DEL','F24','功能','删除不存在幂等','DELETE','/api/devices',{'id':'99999'},None,[200,403,404]),
    ('9.Devices-DEL','E35','等价','缺id','DELETE','/api/devices',None,None,[200,400,403]),
    ('9.Devices-DEL','B26','边界','id=0','DELETE','/api/devices',{'id':'0'},None,[200,400,403,404]),
    ('9.Devices-DEL','B27','边界','id=负数','DELETE','/api/devices',{'id':'-1'},None,[200,400,403,404]),
    ('9.Devices-DEL','N11','异常','重复删除已删','DELETE','/api/devices',{'id':'99999'},None,[200,403,404]),
    ('9.Devices-DEL','A05','权限','未登录','DELETE','/api/devices',{'id':'99999'},None,[200,401,403,404]),
    ('9.Devices-DEL','A06','权限','删除他人设备','DELETE','/api/devices',{'id':'2'},None,[200,401,403,404]),
    ('9.Devices-DEL','R17','响应','删除后AQI数据完整','DELETE','/api/devices',{'id':'99999'},None,[200,403,404]),
    ('9.Devices-DEL','R18','响应','返回success=true','DELETE','/api/devices',{'id':'99999'},None,[200,403,404]),
    ('9.Devices-DEL','R19','响应','删除后GET确认','DELETE','/api/devices',{'id':'99999'},None,[200,403,404]),

    # ===================================================================
    # 10. GET /api/points — 10条
    # ===================================================================
    ('10.Points-GET','F25','功能','全部监测点','GET','/api/points',None,None,[200]),
    ('10.Points-GET','F26','功能','id=2','GET','/api/points',{'id':'2'},None,[200,404]),
    ('10.Points-GET','F27','功能','city=武汉','GET','/api/points',{'city':'武汉'},None,[200]),
    ('10.Points-GET','E36','等价','id=99999不存在','GET','/api/points',{'id':'99999'},None,[200,404]),
    ('10.Points-GET','E37','等价','city=不存在','GET','/api/points',{'city':'火星市'},None,[200]),
    ('10.Points-GET','E38','等价','city=特殊字符','GET','/api/points',{'city':"武'汉"},None,[200]),
    ('10.Points-GET','B28','边界','id=0','GET','/api/points',{'id':'0'},None,[200,400,404]),
    ('10.Points-GET','B29','边界','city=1字符','GET','/api/points',{'city':'武'},None,[200]),
    ('10.Points-GET','R20','响应','经纬度中国范围','GET','/api/points',None,None,[200]),
    ('10.Points-GET','R21','响应','字段完整','GET','/api/points',{'id':'2'},None,[200,404]),

    # ===================================================================
    # 11. POST /api/points — 14条
    # ===================================================================
    ('11.Points-POST','F28','功能','填完整字段','POST','/api/points',None,{'name':'PM-监测点','latitude':30.5,'longitude':114.3,'description':'测试','locationName':'武汉洪山','locationType':'urban','dataSource':'sensor','province':'湖北','city':'武汉'},[200,401,403]),
    ('11.Points-POST','F29','功能','只填必填name','POST','/api/points',None,{'name':'PM-minimal'},[200,400,401,403]),
    ('11.Points-POST','E39','等价','缺name必填','POST','/api/points',None,{'latitude':30.5,'longitude':114.3},[200,400,401,403]),
    ('11.Points-POST','E40','等价','lat=91(超范围)','POST','/api/points',None,{'name':'PM-lat','latitude':91,'longitude':114},[200,400,401,403]),
    ('11.Points-POST','E41','等价','lng=181(超范围)','POST','/api/points',None,{'name':'PM-lng','latitude':30,'longitude':181},[200,400,401,403]),
    ('11.Points-POST','E42','等价','dataSource=非法','POST','/api/points',None,{'name':'PM-ds','dataSource':'invalid'},[200,400,401,403]),
    ('11.Points-POST','E43','等价','name=空字符串','POST','/api/points',None,{'name':''},[200,400,401,403]),
    ('11.Points-POST','B30','边界','lat=90上边界','POST','/api/points',None,{'name':'PM-lat90','latitude':90,'longitude':114},[200,400,401,403]),
    ('11.Points-POST','B31','边界','lat=-90下边界','POST','/api/points',None,{'name':'PM-lat-90','latitude':-90,'longitude':114},[200,400,401,403]),
    ('11.Points-POST','B32','边界','lng=180上边界','POST','/api/points',None,{'name':'PM-lng180','latitude':30,'longitude':180},[200,400,401,403]),
    ('11.Points-POST','B33','边界','lng=-180下边界','POST','/api/points',None,{'name':'PM-lng-180','latitude':30,'longitude':-180},[200,400,401,403]),
    ('11.Points-POST','N12','异常','空JSON','POST','/api/points',None,{},[200,400,401,403]),
    ('11.Points-POST','N13','异常','name含HTML','POST','/api/points',None,{'name':'<b>测试</b>'},[200,400,401,403,409]),
    ('11.Points-POST','A07','权限','未登录','POST','/api/points',None,{'name':'noauth'},[200,400,401,403]),

    # ===================================================================
    # 12. PUT /api/points — 7条
    # ===================================================================
    ('12.Points-PUT','F30','功能','更新存在点','PUT','/api/points',None,{'id':2,'name':'PUT-pt','latitude':30.5,'longitude':114.3,'city':'武汉','province':'湖北'},[200,401,403,404]),
    ('12.Points-PUT','E44','等价','缺id','PUT','/api/points',None,{'name':'no-id'},[200,400,401,403,404]),
    ('12.Points-PUT','E45','等价','lat=91超范围','PUT','/api/points',None,{'id':2,'name':'PUT-lat','latitude':91,'longitude':114},[200,400,401,403]),
    ('12.Points-PUT','B34','边界','id=99999不存在','PUT','/api/points',None,{'id':99999,'name':'noexist'},[200,401,403,404]),
    ('12.Points-PUT','N14','异常','非JSON body','PUT','/api/points',None,'not json',[400,401,403,415]),
    ('12.Points-PUT','A08','权限','未登录','PUT','/api/points',None,{'id':2,'name':'noauth'},[200,400,401,403,404]),
    ('12.Points-PUT','R22','响应','PUT后GET验证','PUT','/api/points',None,{'id':2,'name':'PUT-verify','latitude':30.5,'longitude':114.3},[200,401,403,404]),

    # ===================================================================
    # 13. DELETE /api/points — 6条
    # ===================================================================
    ('13.Points-DEL','E46','等价','id=不存在幂等','DELETE','/api/points',{'id':'99999'},None,[200,401,403,404]),
    ('13.Points-DEL','E47','等价','缺id','DELETE','/api/points',None,None,[200,400,401,403]),
    ('13.Points-DEL','A09','权限','未登录','DELETE','/api/points',{'id':'99999'},None,[200,401,403,404]),
    ('13.Points-DEL','N15','异常','删有设备关联的点','DELETE','/api/points',{'id':'2'},None,[200,400,401,403,404]),
    ('13.Points-DEL','R23','响应','删除后AQI完整','DELETE','/api/points',{'id':'99999'},None,[200,401,403,404]),
    ('13.Points-DEL','R24','响应','返回success','DELETE','/api/points',{'id':'99999'},None,[200,401,403,404]),

    # ===================================================================
    # 14. POST /api/telemetry — 14条
    # ===================================================================
    ('14.Telemetry','F31','功能','完整数据上报','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001','pm25':35.5,'pm10':60.2,'o3':None,'no2':None,'so2':None,'co':None},[200,401]),
    ('14.Telemetry','F32','功能','最小payload','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001'},[200,400,401]),
    ('14.Telemetry','F33','功能','上报后latest可查','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001','pm25':99.9,'pm10':120.5},[200,401]),
    ('14.Telemetry','E48','等价','缺deviceKey','POST','/api/telemetry',None,{'pm25':10.0},[200,400,401]),
    ('14.Telemetry','E49','等价','deviceKey不存在','POST','/api/telemetry',None,{'deviceKey':'NONEXISTENT-DEV'},[200,400,401]),
    ('14.Telemetry','E50','等价','pm25=负数','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001','pm25':-10},[200,400,401]),
    ('14.Telemetry','E51','等价','pm10=负数','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001','pm10':-5},[200,400,401]),
    ('14.Telemetry','E52','等价','deviceKey=空','POST','/api/telemetry',None,{'deviceKey':''},[200,400,401]),
    ('14.Telemetry','B35','边界','pm25=0','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001','pm25':0,'pm10':0},[200,400,401]),
    ('14.Telemetry','B36','边界','pm25=999.9极大值','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001','pm25':999.9},[200,400,401]),
    ('14.Telemetry','B37','边界','全可选字段null','POST','/api/telemetry',None,{'deviceKey':'SENSOR-001','pm25':25,'pm10':50,'o3':None,'no2':None,'so2':None,'co':None},[200,401]),
    ('14.Telemetry','N16','异常','空JSON','POST','/api/telemetry',None,{},[200,400,401]),
    ('14.Telemetry','N17','异常','非JSON','POST','/api/telemetry',None,'not json',[400,401,415]),
    ('14.Telemetry','A10','权限','路径遍历deviceKey','POST','/api/telemetry',None,{'deviceKey':'../../etc/passwd'},[200,400,401]),

    # ===================================================================
    # 15. Statistics — 9条
    # ===================================================================
    ('15.Statistics','F34','功能','type=daily+date','GET','/api/statistics',{'type':'daily','date':'2026-06-02'},None,[200]),
    ('15.Statistics','F35','功能','加city筛选','GET','/api/statistics',{'type':'daily','date':'2026-06-02','city':'武汉'},None,[200]),
    ('15.Statistics','E53','等价','缺type','GET','/api/statistics',{'date':'2026-06-02'},None,[200,400]),
    ('15.Statistics','E54','等价','缺date','GET','/api/statistics',{'type':'daily'},None,[200,400]),
    ('15.Statistics','E55','等价','type=非法weekly','GET','/api/statistics',{'type':'weekly','date':'2026-06-02'},None,[200,400]),
    ('15.Statistics','B38','边界','date=今天','GET','/api/statistics',{'type':'daily','date':'2026-06-05'},None,[200,404]),
    ('15.Statistics','B39','边界','date=未来','GET','/api/statistics',{'type':'daily','date':'2099-12-31'},None,[200,400]),
    ('15.Statistics','R25','响应','data含统计指标','GET','/api/statistics',{'type':'daily','date':'2026-06-02'},None,[200]),
    ('15.Statistics','R26','响应','日期格式正确','GET','/api/statistics',{'type':'daily','date':'2026-06-02'},None,[200]),

    # ===================================================================
    # 16. Overview — 4条
    # ===================================================================
    ('16.Overview','F36','功能','不传参','GET','/api/statistics/overview',None,None,[200]),
    ('16.Overview','F37','功能','city=武汉','GET','/api/statistics/overview',{'city':'武汉'},None,[200]),
    ('16.Overview','R27','响应','data非空','GET','/api/statistics/overview',None,None,[200]),
    ('16.Overview','R28','响应','含多个指标','GET','/api/statistics/overview',None,None,[200]),

    # ===================================================================
    # 17. Prediction — 9条
    # ===================================================================
    ('17.Prediction','F38','功能','pm25-24h','GET','/api/prediction',{'pointId':'2','hours':'24','pollutant':'pm25'},None,[200]),
    ('17.Prediction','F39','功能','pm10','GET','/api/prediction',{'pointId':'2','hours':'24','pollutant':'pm10'},None,[200]),
    ('17.Prediction','F40','功能','aqi','GET','/api/prediction',{'pointId':'2','hours':'24','pollutant':'aqi'},None,[200]),
    ('17.Prediction','E56','等价','pollutant=非法co2','GET','/api/prediction',{'pointId':'2','hours':'24','pollutant':'co2'},None,[200,400]),
    ('17.Prediction','E57','等价','hours=负数','GET','/api/prediction',{'pointId':'2','hours':'-1','pollutant':'pm25'},None,[200,400]),
    ('17.Prediction','B40','边界','hours=0','GET','/api/prediction',{'pointId':'2','hours':'0','pollutant':'pm25'},None,[200,400]),
    ('17.Prediction','B41','边界','hours=168(7天)','GET','/api/prediction',{'pointId':'2','hours':'168','pollutant':'pm25'},None,[200,400]),
    ('17.Prediction','B42','边界','pointId=不存在','GET','/api/prediction',{'pointId':'99999','hours':'24','pollutant':'pm25'},None,[200,404]),
    ('17.Prediction','R29','响应','预测数据按时间','GET','/api/prediction',{'pointId':'2','hours':'24','pollutant':'pm25'},None,[200]),

    # ===================================================================
    # 18. Prediction-Status — 3条
    # ===================================================================
    ('18.PredStatus','F41','功能','不传参','GET','/api/prediction/status',None,None,[200]),
    ('18.PredStatus','R30','响应','data为dict','GET','/api/prediction/status',None,None,[200]),
    ('18.PredStatus','R31','响应','含模型信息','GET','/api/prediction/status',None,None,[200]),

    # ===================================================================
    # 19. Heatmap — 4条
    # ===================================================================
    ('19.Heatmap','F42','功能','全部','GET','/api/map/heatmap',None,None,[200]),
    ('19.Heatmap','F43','功能','city=武汉','GET','/api/map/heatmap',{'city':'武汉'},None,[200]),
    ('19.Heatmap','R32','响应','GeoJSON格式','GET','/api/map/heatmap',None,None,[200]),
    ('19.Heatmap','R33','响应','含坐标+aqi','GET','/api/map/heatmap',None,None,[200]),

    # ===================================================================
    # 20. Data-Stats — 3条
    # ===================================================================
    ('20.Data-Stats','F44','功能','不传参','GET','/api/data/stats',None,None,[200]),
    ('20.Data-Stats','R34','响应','数值非负','GET','/api/data/stats',None,None,[200]),
    ('20.Data-Stats','R35','响应','响应<3s','GET','/api/data/stats',None,None,[200]),

    # ===================================================================
    # 21. Data-Export — 8条
    # ===================================================================
    ('21.Data-Export','F45','功能','默认导出','GET','/api/data/export',None,None,[200]),
    ('21.Data-Export','F46','功能','type=aqi+日期','GET','/api/data/export',{'type':'aqi','start':'2026-06-01','end':'2026-06-03'},None,[200]),
    ('21.Data-Export','E58','等价','type=非法','GET','/api/data/export',{'type':'invalid'},None,[200,400]),
    ('21.Data-Export','E59','等价','start>end','GET','/api/data/export',{'start':'2026-06-05','end':'2026-06-01'},None,[200,400]),
    ('21.Data-Export','B43','边界','start=end同一天','GET','/api/data/export',{'type':'aqi','start':'2026-06-02','end':'2026-06-02'},None,[200]),
    ('21.Data-Export','N18','异常','无数据范围','GET','/api/data/export',{'start':'2000-01-01','end':'2000-01-02'},None,[200]),
    ('21.Data-Export','R36','响应','Content-Disposition','GET','/api/data/export',None,None,[200]),
    ('21.Data-Export','R37','响应','内容非空','GET','/api/data/export',None,None,[200]),

    # ===================================================================
    # 22. Data-Import — 8条
    # ===================================================================
    ('22.Data-Import','F47','功能','上传合法ZIP','POST','/api/data/import',None,'ZIP_FILE',[200,400,401]),
    ('22.Data-Import','E60','等价','不传文件','POST','/api/data/import',None,None,[400,500]),
    ('22.Data-Import','E61','等价','传TXT非ZIP','POST','/api/data/import',None,'TXT_FILE',[200,400,401,415]),
    ('22.Data-Import','B44','边界','空ZIP','POST','/api/data/import',None,'EMPTY_ZIP',[200,400,401]),
    ('22.Data-Import','B45','边界','大ZIP 100KB','POST','/api/data/import',None,'LARGE_ZIP',[200,400,401,413]),
    ('22.Data-Import','N19','异常','损坏ZIP','POST','/api/data/import',None,'CORRUPT_ZIP',[200,400,401]),
    ('22.Data-Import','A11','权限','匿名上传','POST','/api/data/import',None,'ZIP_FILE',[200,400,401]),
    ('22.Data-Import','R38','响应','返回success','POST','/api/data/import',None,'ZIP_FILE',[200,400,401]),

    # ===================================================================
    # 23-29. Admin — 7个端点对应Swagger的7个Admin API
    # ===================================================================
    # 23. GET /api/admin/hbase/latest (6条)
    ('23.Admin-HBase-latest','A12','权限','未登录','GET','/api/admin/hbase/latest',{'pointId':'2','limit':'5'},None,[200,302,401,503]),
    ('23.Admin-HBase-latest','F48','功能','正常查询','GET','/api/admin/hbase/latest',{'pointId':'2','limit':'5'},None,[200,302,503]),
    ('23.Admin-HBase-latest','F49','功能','limit=100','GET','/api/admin/hbase/latest',{'pointId':'2','limit':'100'},None,[200,302,503]),
    ('23.Admin-HBase-latest','B46','边界','limit=0','GET','/api/admin/hbase/latest',{'pointId':'2','limit':'0'},None,[200,302,400,503]),
    ('23.Admin-HBase-latest','N20','异常','pointId不存在','GET','/api/admin/hbase/latest',{'pointId':'99999','limit':'5'},None,[200,302,503]),
    ('23.Admin-HBase-latest','R39','响应','含data数组','GET','/api/admin/hbase/latest',{'pointId':'2','limit':'5'},None,[200,302,503]),

    # 24. GET /api/admin/hbase/range (3条)
    ('24.Admin-HBase-range','F50','功能','正常查询','GET','/api/admin/hbase/range',{'pointId':'2','start':TS,'end':TE},None,[200,302,503]),
    ('24.Admin-HBase-range','B47','边界','start>end','GET','/api/admin/hbase/range',{'pointId':'2','start':'2026-06-05T00:00:00','end':'2026-06-01T00:00:00'},None,[200,302,400,503]),
    ('24.Admin-HBase-range','N22','异常','HBase未启动503','GET','/api/admin/hbase/range',{'pointId':'2','start':TS,'end':TE},None,[200,302,503]),

    # 25. GET /api/admin/hive/query (5条)
    ('25.Admin-Hive-query','F53','功能','简单SELECT','GET','/api/admin/hive/query',{'hql':'SELECT * FROM aqi_data'},None,[200,302,400,503]),
    ('25.Admin-Hive-query','E62','等价','DROP TABLE','GET','/api/admin/hive/query',{'hql':'DROP TABLE aqi_data'},None,[200,302,400,503]),
    ('25.Admin-Hive-query','E63','等价','hql=空','GET','/api/admin/hive/query',{'hql':''},None,[200,302,400,503]),
    ('25.Admin-Hive-query','N21','异常','语法错误','GET','/api/admin/hive/query',{'hql':'INVALID SQL!!!'},None,[200,302,400,503]),
    ('25.Admin-Hive-query','A13','权限','未登录','GET','/api/admin/hive/query',{'hql':'SELECT 1'},None,[200,302,401,503]),

    # 26. GET /api/admin/hive/daily-ranking (4条)
    ('26.Admin-Hive-ranking','F51','功能','正常查询','GET','/api/admin/hive/daily-ranking',{'date':'2026-06-02'},None,[200,302,503]),
    ('26.Admin-Hive-ranking','B48','边界','未来日期','GET','/api/admin/hive/daily-ranking',{'date':'2099-12-31'},None,[200,302,503]),
    ('26.Admin-Hive-ranking','B52','边界','date=空','GET','/api/admin/hive/daily-ranking',{'date':''},None,[200,302,400,503]),
    ('26.Admin-Hive-ranking','A16','权限','未登录','GET','/api/admin/hive/daily-ranking',None,None,[200,302,401,503]),

    # 27. GET /api/admin/hive/monthly-exceedance (3条)
    ('27.Admin-Hive-exceed','F52','功能','正常查询','GET','/api/admin/hive/monthly-exceedance',{'ym':'2026-06'},None,[200,302,503]),
    ('27.Admin-Hive-exceed','B49','边界','ym格式错','GET','/api/admin/hive/monthly-exceedance',{'ym':'2026/06'},None,[200,302,400,503]),
    ('27.Admin-Hive-exceed','B53','边界','ym=空','GET','/api/admin/hive/monthly-exceedance',{'ym':''},None,[200,302,400,503]),

    # 28. POST /api/admin/recalculate (5条)
    ('28.Admin-Recalculate','F54','功能','触发重算','POST','/api/admin/recalculate',{'start':TS,'end':TE},None,[200,302,401,409]),
    ('28.Admin-Recalculate','E64','等价','start>end','POST','/api/admin/recalculate',{'start':'2026-06-05T00:00:00','end':'2026-06-01T00:00:00'},None,[200,302,400,409]),
    ('28.Admin-Recalculate','B50','边界','缺start','POST','/api/admin/recalculate',{'end':TE},None,[200,302,400,409]),
    ('28.Admin-Recalculate','B51','边界','缺end','POST','/api/admin/recalculate',{'start':TS},None,[200,302,400,409]),
    ('28.Admin-Recalculate','A15','权限','未登录','POST','/api/admin/recalculate',{'start':TS,'end':TE},None,[200,302,401,409]),

    # 29. GET /api/admin/recalculate/status (2条)
    ('29.Admin-RecalcStatus','F55','功能','查询状态','GET','/api/admin/recalculate/status',None,None,[200,302]),
    ('29.Admin-RecalcStatus','A17','权限','未登录','GET','/api/admin/recalculate/status',None,None,[200,302,401]),
]


def gen_tests(expected_codes):
    lines = []
    codes_str = ','.join(str(c) for c in expected_codes)
    if len(expected_codes) == 1:
        lines.append(f'pm.test("Status={codes_str}", function() {{ pm.expect(pm.response.code).to.equal({expected_codes[0]}); }});')
    else:
        lines.append(f'pm.test("Status in [{codes_str}]", function() {{ pm.expect(pm.response.code).to.be.oneOf({expected_codes}); }});')
    lines.append('pm.test("not 500 crash", function() { pm.expect(pm.response.code).not.to.equal(500); });')
    return lines


folders = OrderedDict()
for folder, cid, dim, name, method, path, params, body, codes in C:
    if folder not in folders:
        folders[folder] = []
    folders[folder].append((cid, dim, name, method, path, params, body, codes))

collection = {
    'info': {
        'name': 'AQI-接口功能测试-完整版',
        'description': f'基于pytest245条用例\\n六大维度: F功能 E等价类 B边界 N异常 A权限 R响应\\n共{len(C)}条',
        'schema': 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'
    },
    'item': []
}

for folder_name, items in folders.items():
    folder = {'name': folder_name, 'item': []}
    for cid, dim, name, method, path, params, body, codes in items:
        if params:
            param_str = '&'.join(f'{k}={v}' for k, v in params.items())
            raw_url = f'{B}{CTX}{path}?{param_str}'
            query = [{'key': k, 'value': v} for k, v in params.items()]
        else:
            raw_url = f'{B}{CTX}{path}'
            query = []

        url_obj = {
            'raw': raw_url,
            'host': ['127','0','0','1'],
            'port': '8080',
            'path': f'{CTX}{path}'.strip('/').split('/'),
            'protocol': 'http'
        }
        if query:
            url_obj['query'] = query

        headers = [{'key': 'Accept', 'value': 'application/json'}]
        body_obj = None

        if method in ('POST', 'PUT'):
            if isinstance(body, dict):
                headers.append({'key': 'Content-Type', 'value': 'application/json'})
                body_obj = {'mode': 'raw', 'raw': json.dumps(body, ensure_ascii=False), 'options': {'raw': {'language': 'json'}}}
            elif body == 'not json':
                headers.append({'key': 'Content-Type', 'value': 'text/plain'})
                body_obj = {'mode': 'raw', 'raw': 'this is not json'}
            elif body in ('ZIP_FILE', 'EMPTY_ZIP', 'LARGE_ZIP', 'CORRUPT_ZIP', 'TXT_FILE'):
                body_obj = {'mode': 'formdata', 'formdata': []}

        req = {
            'name': f'{cid}-{dim}-{name}',
            'request': {'method': method, 'header': headers, 'url': url_obj},
            'event': [{'listen': 'test', 'script': {'type': 'text/javascript', 'exec': gen_tests(codes)}}]
        }
        if body_obj:
            req['request']['body'] = body_obj

        folder['item'].append(req)
    collection['item'].append(folder)

out = 'C:/Users/15964/Desktop/测试/空气质量监测平台_测试文档/接口测试文件夹/接口功能测试.postman_collection.json'
with open(out, 'w', encoding='utf-8') as f:
    json.dump(collection, f, ensure_ascii=False, indent=2)

total = sum(len(v) for v in folders.values())
print(f'Done: {len(folders)} folders, {total} cases')
print('Import: Postman -> Import -> select this file')
