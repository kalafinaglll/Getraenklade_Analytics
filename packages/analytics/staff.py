from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class StaffSummary:
    revenue_per_hour: Decimal | None
    orders_per_hour: Decimal | None
    idle_hours: Decimal
    warning: str | None


def summarize_staff(
    revenue: Decimal, orders: Decimal, scheduled_hours: Decimal, demand_hours: Decimal | None
) -> StaffSummary:
    """Inputs: revenue, orders, scheduled hours and optional demand hours. Output is descriptive.
    Formula divides by scheduled hours; zero hours is unavailable. No sensitive attributes used.
    """
    if scheduled_hours < 0 or orders < 0 or revenue < 0:
        raise ValueError("staff inputs cannot be negative")
    idle = (
        max(scheduled_hours - demand_hours, Decimal("0"))
        if demand_hours is not None
        else Decimal("0")
    )
    warning = None if demand_hours is not None else "需求工时缺失，闲置工时不可判断"
    return StaffSummary(
        revenue / scheduled_hours if scheduled_hours else None,
        orders / scheduled_hours if scheduled_hours else None,
        idle,
        warning,
    )
