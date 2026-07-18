# Beverage Intelligence

可演示的咖啡与茶饮经营分析 MVP。当前仓库包含核心领域模型、CSV 质量检查基础、确定性销售/利润/供应商/库存 baseline 函数、FastAPI 健康与导入预览 API、Next.js 基础页面和合成模板。真实 POS、短信/邮件、自动改排班和自动采购未实现。

## 启动

```bash
cp .env.example .env
make setup
make dev
```

访问 `http://localhost:3000`、`http://localhost:8000/docs` 和 `http://localhost:8000/health`。迁移执行：`cd backend && alembic upgrade head`。合成门店 seed：`make seed`。

## 验证

```bash
make test
make lint
make typecheck
make format
```

CSV 模板位于 `data/templates/`，导入接口提供 preview/validate/commit 三阶段契约；当前 commit 保存导入批次和质量问题，完整实体行归一化、完整仪表盘和管理报告导出仍待后续迭代。

## 数据与隐私

演示数据必须为合成数据，仅保存匿名客户引用；生产接入前需确定保留期限、删除流程、访问审计和匿名化策略，不提交 `.env`、真实客户数据或个人信息。
