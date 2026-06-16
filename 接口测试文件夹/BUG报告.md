# BUG 报告 — 空气质量监测平台接口测试

> 测试时间：2026-06-03 / 更新 2026-06-05（Postman 249条验证）
> 测试方式：pytest 245条 + Postman 249条 双轨验证
> 发现缺陷：8 个
> 
> **编号映射**：本文 BUG-001~008 对应全局编号 BUG-API-002~009（全局 BUG-API-001 为手工测试发现的 HTTP 状态码缺陷）

---

## BUG-001：边界值输入导致 POST/PUT /api/devices 返回 500

| 属性 | 内容 |
|------|------|
| **严重程度** | 🔴 高 |
| **优先级** | P1 |
| **接口** | POST /api/devices、PUT /api/devices |
| **触发条件** | name 字段长度 = 255 或 256 个字符（POST 和 PUT 均受影响） |
| **复现步骤** | 1. 登录管理员账号 2. POST/PUT /api/devices，请求体中 name 为 255/256 个"测"字 |
| **预期结果** | 200（255字符合法）或 400（超出限制） |
| **实际结果** | HTTP 500 Internal Server Error，响应体 `{"success":false,"message":"服务器内部错误","code":500}` |
| **根因推测** | 数据库字段长度限制或应用层未做长度校验，超长字符串导致 SQL 异常或内存溢出 |
| **建议修复** | 在 Controller 层添加 @Size(max=255) 校验注解 |

---

## BUG-002：引用不存在的监测点 ID 导致 POST /api/devices 返回 500

| 属性 | 内容 |
|------|------|
| **严重程度** | 🔴 高 |
| **优先级** | P1 |
| **接口** | POST /api/devices |
| **触发条件** | monitoringPointId = 99999（不存在的外键）或 0 |
| **复现步骤** | 1. 登录管理员 2. POST /api/devices，`{"name":"test", "monitoringPointId":99999}` |
| **预期结果** | 400 Bad Request（"监测点不存在"） |
| **实际结果** | HTTP 500 Internal Server Error |
| **根因推测** | 外键引用不存在时未做前置校验，数据库层抛异常未捕获 |
| **建议修复** | 在 Service 层先查询监测点是否存在，不存在则抛业务异常返回 400 |

---

## BUG-003：超大请求体（1MB）导致 POST /api/devices 返回 500

| 属性 | 内容 |
|------|------|
| **严重程度** | 🔴 高 |
| **优先级** | P2 |
| **接口** | POST /api/devices |
| **触发条件** | 请求体 name 字段 = 1MB 字符串 |
| **复现步骤** | 1. 登录管理员 2. POST /api/devices，body 中包含 1MB 大小的 name 字段 |
| **预期结果** | 400 Bad Request 或 413 Payload Too Large |
| **实际结果** | HTTP 500 Internal Server Error |
| **根因推测** | 未设置请求体大小限制（如 Tomcat maxPostSize / Spring max-request-size） |
| **建议修复** | 配置 `server.tomcat.max-http-form-post-size` 或 `spring.servlet.multipart.max-request-size` |

---

## BUG-004：设备名称字段未做 XSS 过滤

| 属性 | 内容 |
|------|------|
| **严重程度** | 🟡 中 |
| **优先级** | P2 |
| **接口** | POST /api/devices |
| **触发条件** | name 字段包含 `<script>alert("xss")</script>` |
| **复现步骤** | 1. 登录管理员 2. POST /api/devices，name=`<script>alert("xss")</script>` 3. 查询该设备 |
| **预期结果** | 400（拒绝）或返回转义后的文本（`&lt;script&gt;...`） |
| **实际结果** | 200 创建成功，返回原始 `<script>` 标签未转义 |
| **安全影响** | 若前端直接渲染 name 字段而不转义，会触发存储型 XSS 攻击 |
| **建议修复** | 前端渲染时使用 `textContent` 而非 `innerHTML`；后端可选做输入过滤 |

---

## BUG-005：不传文件时 POST /api/data/import 返回 500

| 属性 | 内容 |
|------|------|
| **严重程度** | 🟡 中 |
| **优先级** | P2 |
| **接口** | POST /api/data/import |
| **触发条件** | 不传 file 参数（multipart/form-data 中无文件） |
| **复现步骤** | 1. POST /api/data/import，不带任何文件 |
| **预期结果** | 400 Bad Request（"请上传文件"） |
| **实际结果** | HTTP 500 Internal Server Error |
| **根因推测** | 未校验 `MultipartFile` 参数是否为空，直接调用了 `.getInputStream()` 等方法导致 NullPointerException |
| **建议修复** | Controller 中对 `@RequestParam MultipartFile` 做空值判断 |

---

## BUG-006：POST /api/telemetry 接口全部场景返回 500

| 属性 | 内容 |
|------|------|
| **严重程度** | 🔴 高 |
| **优先级** | P0 |
| **接口** | POST /api/telemetry |
| **触发条件** | 任何请求（正常上报、最小 payload、边界值、负数 pm25 等全部 8 个测试场景） |
| **复现步骤** | 1. POST /api/telemetry，`{"deviceKey":"SENSOR-001","pm25":35.5,"pm10":60.2}` |
| **预期结果** | 200 上报成功 或 401 未认证 |
| **实际结果** | HTTP 500 Internal Server Error，`{"success":false,"message":"服务器内部错误","code":500}` |
| **影响范围** | 整个遥测上报功能不可用——所有设备无法上报数据，AQI 数据将停止更新 |
| **根因推测** | 数据库连接异常、deviceKey 外键关联的设备表数据变更导致 NPE，或 SensorDataService 注入失败 |
| **建议修复** | 检查 tomcat 日志中的异常堆栈；在 Service 层对 device 空值做防御性判断，返回 400 而非 500 |

---

## BUG-007：GET /api/aqi/trend groupBy=monthly/quarterly 返回 500

| 属性 | 内容 |
|------|------|
| **严重程度** | 🔴 高 |
| **优先级** | P1 |
| **接口** | GET /api/aqi/trend |
| **触发条件** | groupBy=monthly 或 groupBy=quarterly（daily 正常） |
| **复现步骤** | 1. GET /api/aqi/trend?pointId=2&groupBy=monthly&start=2026-06-01T00:00:00&end=2026-06-03T23:59:59 |
| **预期结果** | 200，返回按月聚合的趋势数据 |
| **实际结果** | HTTP 500 Internal Server Error，`{"success":false,"message":"服务器内部错误","code":500}` |
| **根因推测** | monthly/quarterly 聚合查询因数据量不足或 SQL 语法错误导致异常；可能用了数据库不支持的日期函数 |
| **建议修复** | 检查 monthly/quarterly 聚合的 SQL 逻辑，对空数据集做兼容处理 |

---

## BUG-008：POST /api/data/import 全部场景返回 500

| 属性 | 内容 |
|------|------|
| **严重程度** | 🔴 高 |
| **优先级** | P1 |
| **接口** | POST /api/data/import |
| **触发条件** | 任何文件上传场景（合法 ZIP、空 ZIP、非 ZIP 文件、大文件等全部 7 个测试场景均 500） |
| **复现步骤** | 1. POST /api/data/import，上传任意 ZIP 文件 |
| **预期结果** | 200 导入成功 或 400 格式错误 |
| **实际结果** | HTTP 500 Internal Server Error，部分请求报 `InvalidContentTypeException` |
| **影响范围** | 数据导入功能完全不可用 |
| **根因推测** | Content-Type 校验逻辑问题——未正确识别 multipart/form-data，或导入服务依赖的数据库/存储不可用 |
| **建议修复** | 检查文件上传的 Content-Type 处理逻辑；在 Controller 中对 MultipartFile 参数做空值和类型校验 |

---

## 缺陷统计

| 严重程度 | 数量 | BUG编号 |
|---------|------|---------|
| 🔴 高 | 6 | BUG-001(边界长度) BUG-002(外键) BUG-003(1MB) BUG-006(Telemetry) BUG-007(trend) BUG-008(Data Import) |
| 🟡 中 | 2 | BUG-004(XSS) BUG-005(缺文件参数) |
| 🟢 低 | 0 | — |
| **合计** | **8** | |

## 影响范围

| 接口 | 影响 |
|------|------|
| POST /api/telemetry | 🚨 **完全不可用**——所有设备无法上报数据 |
| POST /api/data/import | 🚨 **完全不可用**——数据导入功能瘫痪 |
| GET /api/aqi/trend | ⚠️ 月度/季度趋势查询不可用（日趋势正常） |
| POST /api/devices | ⚠️ 边界输入（超长name、不存在外键、超大body）触发崩溃 |
| PUT /api/devices | ⚠️ 超长 name 触发崩溃 |

## 测试覆盖说明

- **pytest**（245条）：发现 BUG-001 ~ BUG-005
- **Postman**（249条）：验证全部 8 个 BUG，新增发现 BUG-006 ~ BUG-008
- 缺陷均由**边界值测试**和**异常场景测试**发现，正常功能测试**无法**覆盖

传统"2-3 条用例/接口"的测试策略**无法发现**这类缺陷。
