# 核心实体关系

基础域模型使用 `organization_id` 作为每个租户业务表的隔离键；Repository/API 层必须从认证上下文取得该值，不能信任请求体。当前不使用软删除：导入批次、审计和分析运行需要保留历史，业务实体的删除策略在产品确认后另行设计。

```text
Organization
├── User
├── Store
│   ├── Product ── ProductVariant
│   │             └── Recipe ── RecipeIngredient ── Ingredient
│   ├── Employee ── Shift
│   ├── Customer ── MembershipEvent
│   ├── Sale ── SaleItem ── Product
│   ├── PurchaseOrder ── PurchaseOrderItem ── Ingredient
│   └── InventoryCount / InventoryMovement ── Ingredient
├── Supplier ── SupplierOffer ── Ingredient
├── DataImport ── DataQualityIssue
├── AnalysisRun ── Recommendation
```

## 关系与边界

- `Organization` 是租户根；`User`、`Store` 和所有业务/分析实体均通过 `organization_id` 隔离。
- `Product` 属于门店；`Recipe` 是商品的版本化配方，`RecipeIngredient` 指向门店原料和明确数量单位。
- `Sale` 是订单头，`SaleItem` 是商品行；销售、采购、盘点和排班事件都保存带时区的时间和门店本地 `business_date`。
- `SupplierOffer` 记录报价、运费、起订量、账期、交付周期和有效期；它不等于实际采购承诺。
- `DataImport` 保存文件批次和映射版本，`DataQualityIssue` 保存行级可读错误。导入 commit 以批次为事务边界。
- `AnalysisRun` 固定输入期间、指标版本和质量状态；`Recommendation` 只能引用该运行的结构化证据。

## 约束

跨组织外键必须在应用层校验父记录的 `organization_id` 相同；未来使用 PostgreSQL Row-Level Security 时仍保留应用层校验。金额使用 `NUMERIC(18,6)`，数量使用同精度 Numeric 并在列中保存 `unit`；时间使用 timezone-aware timestamp。
