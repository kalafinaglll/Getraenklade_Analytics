# ADR 0002：财务金额与时间语义

- 状态：Accepted
- 日期：2026-07-18

## 决策

所有财务路径使用 Decimal 与 PostgreSQL NUMERIC；统一舍入策略由应用配置并测试。事件时间存 UTC `timestamptz`，另存按门店 IANA 时区推导的 `business_date`；跨午夜归属由门店 `business_day_cutoff` 决定。

## 后果

避免浮点误差和服务器时区差异。产品必须在上线前确定含税/未税、币种换算、退款和营业日边界；未确定时相关结果不能伪装成精确结论。
