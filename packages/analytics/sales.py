from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class SalesSummary:
    """Inputs: net sales, valid order count. Output: exact Decimal metrics.

    Formula: average order value = revenue / orders. Assumptions: refunds are already netted.
    Boundary: zero orders yields None, never an invented zero.
    """

    revenue: Decimal
    orders: int
    average_order_value: Decimal | None


def summarize_sales(revenue: Decimal, orders: int) -> SalesSummary:
    if orders < 0:
        raise ValueError("orders cannot be negative")
    average = revenue / orders if orders else None
    return SalesSummary(revenue=revenue, orders=orders, average_order_value=average)
