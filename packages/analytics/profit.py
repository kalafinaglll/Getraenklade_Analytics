from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal


@dataclass(frozen=True)
class ProfitResult:
    standard_cost: Decimal
    gross_profit: Decimal
    gross_margin: Decimal | None
    contribution_margin: Decimal | None
    warning: str | None


def calculate_profit(
    sales: Decimal, standard_cost: Decimal, channel_fees: Decimal = Decimal("0")
) -> ProfitResult:
    """Inputs: sales, direct standard cost, channel fees. Output: Decimal profit metrics.

    Formula: gross profit = sales - cost; contribution = sales - cost - fees.
    Assumptions: all inputs share currency and tax basis. Boundary: zero sales has no margin.
    Missing values must be rejected by callers, not replaced with zero.
    """
    if sales is None or standard_cost is None or channel_fees is None:
        raise ValueError("sales, standard_cost and channel_fees are required")
    gross = sales - standard_cost
    contribution = gross - channel_fees
    return ProfitResult(standard_cost, gross, gross / sales if sales else None, contribution, None)


def round_money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
