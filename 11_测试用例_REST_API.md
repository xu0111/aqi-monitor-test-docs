# 测试用例 - REST API 模块

## 接口清单

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/aqi/latest | 获取所有监测点最新 AQI 数据 |
| GET | /api/aqi/now | 获取指定监测点最新数据 |
| GET | /api/devices | 获取设备列表 |
| GET | /api/statistics | 获取日排名统计 |
| GET | /api/map/heatmap | 获取地图热力图数据 |
| GET | /api/prediction/status | 获取预测模型状态 |
| POST | /api/telemetry | 设备遥测数据上报 |
| GET | /api/aqi/history | 历史AQI查询（支持单点/多点/按城市） |
| GET | /api/statistics/overview | 首页统计概览 |
| POST | /api/devices | 注册新设备（需管理员登录） |
| PUT | /api/devices | 更新设备（需管理员登录） |
| DELETE | /api/devices | 删除设备（需管理员登录） |

---

## 一、GET /api/aqi/latest — 获取所有监测点最新AQI

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-01 | 最新AQI | 正常获取所有监测点最新AQI | P0 | /api/aqi/latest | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/latest | GET | Content-Type: application/json | 无 | 无 | 200 | `{"success":true,"data":[...]}`, data数组长度≥1 |
| TC-API-02 | 最新AQI | 返回数据结构完整性 | P1 | /api/aqi/latest | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/latest | GET | Content-Type: application/json | 无 | 无 | 200 | 每条记录包含 id/monitoringPointId/pm25/pm10/o3/no2/so2/co/aqi/aqiLevel/primaryPollutant/pointName/recordedAt |
| TC-API-03 | 最新AQI | Content-Type为JSON | P1 | /api/aqi/latest | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/latest | GET | 无 | 无 | 无 | 200 | 响应头 Content-Type: application/json;charset=UTF-8 |

## 二、GET /api/aqi/now — 获取指定监测点最新数据

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-04 | 指定监测点 | 获取指定监测点最新数据 | P1 | /api/aqi/now | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/now?pointId=1 | GET | Content-Type: application/json | Query | pointId=1 | 200 | `{"success":true,"data":{...}}`, data为单条记录对象, aqi字段有值 |
| TC-API-05 | 指定监测点 | 查询不存在的监测点 | P1 | /api/aqi/now | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/now?pointId=99999 | GET | Content-Type: application/json | Query | pointId=99999 | 200(缺陷BUG-API-001应为404) | `{"success":false,"message":"该监测点暂无数据","code":404}` |
| TC-API-06 | 指定监测点 | 缺少必填参数 | P2 | /api/aqi/now | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/now | GET | Content-Type: application/json | Query | 无（不带pointId） | 400 | 返回错误提示 |

## 三、GET /api/devices — 获取设备列表

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-07 | 设备管理 | 获取设备列表 | P0 | /api/devices | 服务运行中 | http://localhost:8080/aqi-monitor/api/devices | GET | Content-Type: application/json | 无 | 无 | 200 | `{"success":true,"data":[...]}`, data为数组, 含deviceKey/name/type/status等字段 |
| TC-API-08 | 设备管理 | 设备数量正确 | P1 | /api/devices | 服务运行中 | http://localhost:8080/aqi-monitor/api/devices | GET | Content-Type: application/json | 无 | 无 | 200 | data数组长度为16 |
| TC-API-09 | 设备管理 | 请求方法校验 | P2 | /api/devices | 服务运行中 | http://localhost:8080/aqi-monitor/api/devices | POST（错误方法） | Content-Type: application/json | 无 | 无 | 400 | 返回错误信息 |

## 四、GET /api/statistics — 获取日排名统计

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-10 | 统计排名 | 正常获取日排名统计 | P1 | /api/statistics | 服务运行中 | http://localhost:8080/aqi-monitor/api/statistics?type=daily&date=2026-05-31 | GET | Content-Type: application/json | Query | type=daily, date=2026-05-31 | 200 | `{"success":true,"data":[...]}`, data为排名数组, 含rank/pointName/avgAqi/maxAqi/minAqi |
| TC-API-11 | 统计排名 | 缺少必填参数 | P2 | /api/statistics | 服务运行中 | http://localhost:8080/aqi-monitor/api/statistics | GET | Content-Type: application/json | Query | 无（不带type和date） | 400 | `{"success":false,"message":"缺少 type 或 date 参数","code":400}` |

## 五、GET /api/map/heatmap — 获取地图热力图数据

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-12 | 地图热力图 | 获取热力图数据 | P1 | /api/map/heatmap | 服务运行中 | http://localhost:8080/aqi-monitor/api/map/heatmap | GET | Content-Type: application/json | 无 | 无 | 200 | `{"success":true,"data":{"type":"FeatureCollection",...}}`, features数组含15个点 |
| TC-API-13 | 地图热力图 | 热力图点数据完整 | P1 | /api/map/heatmap | 服务运行中 | http://localhost:8080/aqi-monitor/api/map/heatmap | GET | Content-Type: application/json | 无 | 无 | 200 | 单个feature含geometry(coordinates)和properties(name/aqi/aqiLevel/pm25/pm10/updateTime) |

## 六、GET /api/prediction/status — 获取预测模型状态

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-14 | 预测模型 | 获取预测模型状态 | P2 | /api/prediction/status | 服务运行中 | http://localhost:8080/aqi-monitor/api/prediction/status | GET | Content-Type: application/json | 无 | 无 | 200 | `{"success":true,"data":{...}}`, data含modelReady和method字段 |

## 七、POST /api/telemetry — 设备遥测数据上报

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-15 | 遥测上报 | 正常上报遥测数据 | P1 | /api/telemetry | 服务运行中，使用已注册设备Key | http://localhost:8080/aqi-monitor/api/telemetry | POST | Content-Type: application/json | JSON Body | `{"deviceKey":"SENSOR-001","timestamp":"2026-05-31T10:00:00","pm25":35.5,"pm10":60.2,"temperature":25.0,"humidity":65.0}` | 200 | `{"success":true,"data":{"id":...,"aqi":...}}`, data含生成的id和aqi值 |
| TC-API-16 | 遥测上报 | 空请求体校验 | P2 | /api/telemetry | 服务运行中 | http://localhost:8080/aqi-monitor/api/telemetry | POST | Content-Type: application/json | JSON Body | `{}` | 400 | `{"success":false,"message":"deviceKey不能为空","code":400}` |
| TC-API-17 | 遥测上报 | 未注册设备Key上报 | P2 | /api/telemetry | 服务运行中 | http://localhost:8080/aqi-monitor/api/telemetry | POST | Content-Type: application/json | JSON Body | `{"deviceKey":"UNREGISTERED-KEY"}` | 400 | 返回错误提示 |

## 八、跨接口一致性

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-18 | 跨接口 | 统一响应格式 | P1 | 全部7个GET接口 | 服务运行中 | (依次请求7个接口) | GET | Content-Type: application/json | — | — | 200 | 所有接口返回 `{"success":bool,"data":...}` 统一格式 |
| TC-API-19 | 跨接口 | 异常HTTP状态码 | P2 | /api/aqi/now?pointId=99999 | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/now?pointId=99999 | GET | Content-Type: application/json | Query | pointId=99999 | 应为404（当前返回200，缺陷BUG-API-001） | — |

## 九、GET /api/aqi/history — 历史AQI查询

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-20 | 历史查询 | 指定监测点历史AQI（单点+日期范围） | P1 | /api/aqi/history | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/history?pointId=1&start=2026-05-30&end=2026-05-31 | GET | Content-Type: application/json | Query | pointId=1, start=2026-05-30, end=2026-05-31 | 200 | `{"success":true,"data":[...]}`, data为数组 |
| TC-API-21 | 历史查询 | 按城市查询历史数据 | P2 | /api/aqi/history | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/history?city=湛江市&start=2026-05-30&end=2026-05-31 | GET | Content-Type: application/json | Query | city=湛江市, start=2026-05-30, end=2026-05-31 | 200 | data数组中的记录均属于湛江市 |
| TC-API-22 | 历史查询 | 必填参数缺失（start/end） | P2 | /api/aqi/history | 服务运行中 | http://localhost:8080/aqi-monitor/api/aqi/history | GET | Content-Type: application/json | Query | 无（不传start和end） | 400 | 返回错误提示 |

## 十、GET /api/statistics/overview — 首页统计概览

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-23 | 统计概览 | 首页统计概览 | P1 | /api/statistics/overview | 服务运行中 | http://localhost:8080/aqi-monitor/api/statistics/overview | GET | Content-Type: application/json | 无 | 无 | 200 | `{"success":true,"data":{...}}`, data含totalPoints/onlineDevices/realPoints/todayAvgAqi/alertCount |

## 十一、POST /api/devices — 注册新设备

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-24 | 设备管理 | 正常注册新设备 | P1 | /api/devices | 已管理员登录，有效Session | http://localhost:8080/aqi-monitor/api/devices | POST | Content-Type: application/json; Cookie: JSESSIONID={SessionID} | JSON Body | `{"name":"测试设备","type":"sensor","monitoringPointId":1}` | 200 | `{"success":true,"data":{...}}`, data含新设备id和deviceKey |
| TC-API-25 | 设备管理 | 名称为空校验 | P2 | /api/devices | 已管理员登录 | http://localhost:8080/aqi-monitor/api/devices | POST | Content-Type: application/json; Cookie: JSESSIONID={SessionID} | JSON Body | `{"name":"","type":"sensor"}` | 400 | 提示名称为空 |

## 十二、PUT /api/devices — 更新设备

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-26 | 设备管理 | 更新设备名称 | P1 | /api/devices | 已管理员登录，存在目标设备 | http://localhost:8080/aqi-monitor/api/devices | PUT | Content-Type: application/json; Cookie: JSESSIONID={SessionID} | JSON Body | `{"id":1,"name":"湖光主楼传感器A-已修改"}` | 200 | `{"success":true,...}`, 再次GET确认名称已变更 |

## 十三、DELETE /api/devices — 删除设备

| id | 模块 | 用例名称 | 优先级 | 接口名称 | 前置条件 | 请求URL | 请求类型 | 请求头 | 请求参数类型 | 请求参数 | 预期响应状态码 | 预期返回数据 |
|----|------|----------|--------|----------|----------|---------|----------|--------|--------------|----------|----------------|--------------|
| TC-API-27 | 设备管理 | 删除设备 | P1 | /api/devices | 已管理员登录，存在可删除设备 | http://localhost:8080/aqi-monitor/api/devices?id={新注册的设备ID} | DELETE | Cookie: JSESSIONID={SessionID} | Query | id=新注册的设备ID | 200 | `{"success":true,...}`, 再次GET确认该设备已消失 |

---

## 执行结果汇总

| id | 用例名称 | 结果 | 备注 |
|----|----------|------|------|
| TC-API-01 | 正常获取所有监测点最新AQI | ✅ 通过 | 返回15条数据，success=true |
| TC-API-02 | 返回数据结构完整性 | ✅ 通过 | 13个字段完整 |
| TC-API-03 | Content-Type为JSON | ✅ 通过 | application/json;charset=UTF-8 |
| TC-API-04 | 获取指定监测点最新数据 | ✅ 通过 | pointId=1返回单条记录，aqi=55 |
| TC-API-05 | 查询不存在的监测点 | ✅ 通过 | 返回success=false, message="该监测点暂无数据" |
| TC-API-06 | 缺少必填参数 | ✅ 通过 | 返回错误提示 |
| TC-API-07 | 获取设备列表 | ✅ 通过 | data数组16个设备 |
| TC-API-08 | 设备数量正确 | ✅ 通过 | 16个，与页面统计一致 |
| TC-API-09 | 请求方法校验 | ✅ 通过 | POST返回400 |
| TC-API-10 | 正常获取日排名统计 | ✅ 通过 | 10条排名数据，avgAqi范围42~68.71 |
| TC-API-11 | 缺少必填参数 | ✅ 通过 | 返回code=400 |
| TC-API-12 | 获取热力图数据 | ✅ 通过 | FeatureCollection, 15个features |
| TC-API-13 | 热力图点数据完整 | ✅ 通过 | geometry+properties完整 |
| TC-API-14 | 获取预测模型状态 | ✅ 通过 | modelReady=true, 加权多因素模型 |
| TC-API-15 | 正常上报遥测数据 | ✅ 通过 | 返回id=0, aqi=55, primaryPollutant=PM10 |
| TC-API-16 | 空请求体校验 | ✅ 通过 | 返回"deviceKey不能为空" |
| TC-API-17 | 未注册设备Key上报 | ✅ 通过 | 返回错误提示 |
| TC-API-18 | 统一响应格式 | ✅ 通过 | 7个接口均使用{"success","data"}包裹 |
| TC-API-19 | 异常HTTP状态码 | ❌ 失败 | pointId=99999返回HTTP 200而非404 |
| TC-API-20 | 指定监测点历史AQI（单点+日期范围） | ✅ 通过 | pytest 覆盖（test_aqi_history_full.py，18条） |
| TC-API-21 | 按城市查询历史数据 | ✅ 通过 | pytest 覆盖（test_aqi_history_full.py） |
| TC-API-22 | 必填参数缺失（start/end） | ✅ 通过 | pytest 覆盖，返回400 |
| TC-API-23 | 首页统计概览 | ✅ 通过 | pytest 覆盖（test_statistics_prediction_full.py，4条） |
| TC-API-24 | 正常注册新设备（需Cookie） | ✅ 通过 | pytest 覆盖（test_devices_create_full.py，22条） |
| TC-API-25 | 设备名称为空校验 | ✅ 通过 | pytest 覆盖，返回400 |
| TC-API-26 | 更新设备名称（需Cookie） | ✅ 通过 | pytest 覆盖（test_devices_update_full.py，14条） |
| TC-API-27 | 删除设备（需Cookie） | ✅ 通过 | pytest 覆盖（test_devices_delete_full.py，10条） |

**已设计: 27 条 | 全部已通过验证（手工19条 + pytest 245条补充覆盖） | 通过率: 96%（1条因BUG-API-001失败）**
