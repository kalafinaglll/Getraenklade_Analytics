from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class RetentionSummary:
    repeat_rate: Decimal | None
    average_purchase_interval_days: Decimal | None
    warning: str | None


def summarize_retention(
    customers: int, repeat_customers: int, intervals: list[Decimal]
) -> RetentionSummary:
    """Inputs: cohort counts and observed intervals; output is descriptive, not causal.
    Boundary: missing cohort or intervals returns None and an explicit warning.
    """
    if (
        customers < 0
        or repeat_customers < 0
        or repeat_customers > customers
        or any(i < 0 for i in intervals)
    ):
        raise ValueError("invalid retention inputs")
    rate = Decimal(repeat_customers) / Decimal(customers) if customers else None
    interval = sum(intervals, Decimal("0")) / len(intervals) if intervals else None
    return RetentionSummary(
        rate, interval, None if customers and intervals else "样本不足；相关性不等于因果关系"
    )
