from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class SupplierScenario:
    effective_unit_cost: Decimal
    cup_cost_change: Decimal
    contribution_change_month: Decimal
    contribution_change_year: Decimal
    break_even_units: Decimal | None
    payback_months: Decimal | None
    assumptions: tuple[str, ...]


def simulate_supplier_switch(
    current_unit_price: Decimal,
    candidate_unit_price: Decimal,
    freight_per_unit: Decimal,
    usage_per_cup: Decimal,
    monthly_units: Decimal,
    selling_price: Decimal,
    fixed_switching_cost: Decimal,
    monthly_volume_change: Decimal = Decimal("0"),
) -> SupplierScenario:
    """Deterministic scenario; lower purchase price is not assumed to improve profit.

    Formula: effective cost = (candidate + freight) * usage; contribution delta compares
    scenario and baseline after volume change. Boundary: nonpositive contribution cannot break even.
    """
    values = [
        current_unit_price,
        candidate_unit_price,
        freight_per_unit,
        usage_per_cup,
        monthly_units,
        selling_price,
        fixed_switching_cost,
    ]
    if any(value < 0 for value in values) or monthly_volume_change <= Decimal("-1"):
        raise ValueError("scenario inputs are outside valid bounds")
    baseline_cup = selling_price - current_unit_price * usage_per_cup
    candidate_cup = selling_price - (candidate_unit_price + freight_per_unit) * usage_per_cup
    scenario_units = monthly_units * (Decimal("1") + monthly_volume_change)
    monthly_delta = candidate_cup * scenario_units - baseline_cup * monthly_units
    payback = (
        fixed_switching_cost / monthly_delta if monthly_delta > 0 and candidate_cup > 0 else None
    )
    break_even = fixed_switching_cost / candidate_cup if candidate_cup > 0 else None
    return SupplierScenario(
        (candidate_unit_price + freight_per_unit) * usage_per_cup,
        candidate_cup - baseline_cup,
        monthly_delta,
        monthly_delta * 12,
        break_even,
        payback,
        ("销量变化为用户假设", "未包含质量与缺货概率影响"),
    )
