# Beverage Intelligence 数据字典（MVP 契约）

## 通用规则

所有多租户表含 `id`、`organization_id`、`created_at`、`updated_at`；`created_at/updated_at` 为 UTC `timestamptz`。金额为门店币种的 `NUMERIC(18,6)`/Decimal，数量和费率也禁止在财务路径使用 float。业务事实含 `business_date`，由门店 IANA 时区计算。每个事实含 `source_batch_id`。

## 文件与批次

| 实体 | 必填字段 | 说明 |
|---|---|---|
| `upload_batch` | `store_id`, `file_name`, `file_sha256`, `file_type`, `status` | 原始文件版本、状态、映射版本、质量摘要 |
| `column_mapping` | `batch_id`, `source_column`, `target_field`, `mapping_version` | 原列到规范字段，含转换规则和确认人 |
| `quality_issue` | `batch_id`, `row_number`, `severity`, `rule_code`, `message` | 错误/警告及可定位原值；error 阻止规范化 |

## 核心实体

| 实体 | 关键字段 | 粒度/用途 |
|---|---|---|
| `store` | `organization_id`, `name`, `timezone`, `currency`, `business_day_cutoff` | 门店配置；时区为 IANA，如 `Asia/Shanghai` |
| `product` | `sku`, `name`, `category`, `sell_price`, `active` | 门店商品；价格口径与生效时间需记录 |
| `recipe_item` | `product_id`, `ingredient_sku`, `quantity`, `unit` | 一杯/一份商品的 BOM；数量单位必须可换算 |
| `sales_order` | `order_no`, `store_id`, `occurred_at_utc`, `business_date`, `status`, `net_amount`, `member_id` | 一笔订单；退款/取消状态统一处理 |
| `sales_line` | `order_id`, `product_id`, `quantity`, `net_amount`, `discount_amount` | 订单商品行；订单号+行号需幂等 |
| `supplier` | `name`, `status` | 当前或候选供应商 |
| `supplier_price` | `supplier_id`, `ingredient_sku`, `unit_price`, `minimum_order_qty`, `lead_time_days`, `valid_from`, `valid_to` | 报价及有效期；来源可为文件或人工确认 |
| `purchase_line` | `store_id`, `supplier_id`, `ingredient_sku`, `purchased_at_utc`, `business_date`, `quantity`, `unit_cost`, `total_amount` | 采购时间为 UTC instant；`business_date` 按门店 IANA 时区和 cutoff 推导；总额由 Decimal 校验 |
| `inventory_snapshot` | `store_id`, `snapshot_at_utc`, `business_date`, `ingredient_sku`, `quantity`, `unit_cost`, `stock_value`, `count_type` | 盘点时间为 UTC instant；`business_date` 按门店 IANA 时区和 cutoff 推导；用于期末和平均库存 |
| `inventory_adjustment` | `store_id`, `adjustment_at_utc`, `business_date`, `ingredient_sku`, `quantity`, `reason`, `value` | 调整时间为 UTC instant；`business_date` 按门店 IANA 时区和 cutoff 推导；损耗、报废、盘盈亏，reason 必填 |
| `shift` | `employee_ref`, `shift_start_utc`, `shift_end_utc`, `business_date`, `role` | 排班/实际工时，来源需区分 |
| `member` | `member_ref`, `signup_date`, `consent_status` | 最小化会员标识，不存不必要 PII |
| `member_activity` | `member_ref`, `activity_date`, `order_id`, `activity_type` | 会员购买/回访，用于 cohort 留存 |

## 分析与审计实体

| 实体 | 关键字段 | 说明 |
|---|---|---|
| `analysis_run` | `store_id`, `period_start`, `period_end`, `metric_version`, `input_batch_ids`, `status` | 可重跑的分析快照 |
| `metric_value` | `analysis_run_id`, `metric_code`, `dimension_json`, `value_decimal`, `quality_status` | 指标值、维度、质量状态和来源引用 |
| `scenario_run` | `analysis_run_id`, `baseline_inputs`, `scenario_inputs`, `assumption_version` | 供应商模拟输入与版本 |
| `recommendation` | `analysis_run_id`, `rule_code`, `evidence_ids`, `method`, `assumptions`, `impact`, `confidence`, `risks` | 结构化建议；解释文本不得成为事实来源 |

## 导入字段映射

模板最低字段：销售 `order_no, occurred_at, status, sku, quantity, net_amount`；商品 `sku, name, sell_price`；采购 `purchased_at_utc, supplier, ingredient_sku, quantity, unit_cost`；库存 `snapshot_at_utc, ingredient_sku, quantity, unit_cost`；排班 `employee_ref, shift_start, shift_end`；会员 `member_ref, activity_date, activity_type`。采购和库存导入必须生成门店本地 `business_date`，不能把文件日期直接当作业务日。可选字段必须在模板中标明。未知列保留在原始文件但不进入计算。

## 缺失与质量口径

金额、日期、SKU、数量等关键字段缺失为 error；类别、会员标识、配方等视指标而定，可为 warning 并使相关指标标记 `not_available`。禁止用 0 填补未知成本。跨表找不到 SKU/供应商、单位无法换算、重复业务键和金额对账不一致必须报告。
