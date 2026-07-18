# Beverage Intelligence 架构设计

## 1. 总体方案

MVP 采用模块化单体：Next.js Web、FastAPI API/任务入口、PostgreSQL、对象存储（本地开发使用挂载卷）和 Docker Compose。Pandas/NumPy 用于批处理分析，scikit-learn 仅用于后续可验证的统计/风险模型，不用于替代核心财务公式。

```text
Browser -> Next.js -> FastAPI
                         |-> PostgreSQL (租户、规范化数据、指标、证据、审计)
                         |-> Object storage (原始 CSV/XLSX、错误行、导出)
                         |-> Analysis worker (确定性计算、建议规则)
```

## 2. 模块边界

- Identity/Tenant：租户、门店、用户、角色、时区、币种和权限。
- Ingestion：文件校验、解析、模板识别、映射、质量规则、批次状态和幂等。
- Canonical data：销售订单/行、商品、配方、供应商、采购、库存、排班、会员。
- Metrics：按门店/商品/日期计算指标，保存指标版本和运行快照。
- Scenarios：供应商替换参数、基线/情景结果和敏感性分析。
- Recommendations：规则评估、证据引用、解释文本和风险；LLM（非 MVP）只能消费结构化建议。
- Presentation：仪表盘、质量报告、模拟器、建议详情、导出。

## 3. 数据流与状态

上传批次状态为 `received -> parsed -> mapped -> validated -> normalized -> analyzed`；任何阶段失败进入 `failed` 并保留错误详情。规范化数据不可由后续上传静默覆盖，使用 `source_batch_id` 和有效时间/版本追踪。分析任务只读取 `validated/normalized` 数据，并将 `analysis_run` 与批次、配置和代码指标版本绑定。

## 4. 多租户隔离

所有组织拥有显式 `organization_id`；门店、用户和业务事实通过外键关联。Repository 层不接受无组织查询，API 从认证上下文取得组织而不是信任客户端字段。生产 PostgreSQL 进一步使用 Row-Level Security（连接池切换事务级 organization context）；MVP 至少有应用层过滤、复合索引和隔离集成测试。对象存储 key 使用 `organization/{organization_id}/store/{store_id}/batch/{batch_id}`，下载前再次授权。

## 5. 关键技术约束

- PostgreSQL `NUMERIC(18,6)` 保存计算金额，展示层按币种格式化；Python Decimal 上下文和舍入规则集中定义。
- 数据库保存 UTC `timestamptz`；业务日期保存门店时区计算出的 `date`，不能用服务器本地时间推导。
- SQLAlchemy 2 models 与 Alembic migration 为 schema 唯一来源；Pydantic schema 为 API 契约。
- 大文件解析可转后台任务；任务必须幂等（`organization_id + store_id + file_sha256 + mapping_version`），并记录审计事件。相同文件可由同一组织的不同门店分别处理。
- Recharts 只渲染 API 返回的已聚合结果，不在浏览器重新计算财务指标。

## 6. 可观测性与安全

记录 request id、tenant id、batch id、analysis run id、耗时、行数和错误码；日志禁止原始会员隐私字段。上传限制文件大小/类型并进行病毒扫描接口预留。会员标识采用不可逆内部 ID，最小化保存个人信息，导出需审计。密钥仅来自环境变量/密钥管理，不进入仓库。

## 7. 测试策略

Pytest 覆盖 Decimal 公式、时区边界、导入规则、重复执行和租户隔离；Vitest 覆盖表格/图表口径和格式化；Playwright 覆盖上传→质量报告→分析→建议及供应商模拟主流程。演示数据的固定期望值作为回归基线。

## 8. 演进路径

先以模块化单体稳定数据契约和指标版本；第二阶段增加任务队列、供应商报价历史和预测性缺货风险；第三阶段再评估 POS 连接器、数据仓库/列式存储、细粒度权限及自然语言问答。只有在吞吐、团队边界或部署独立性有证据时才拆分服务。
