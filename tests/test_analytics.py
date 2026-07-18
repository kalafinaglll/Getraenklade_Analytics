from decimal import Decimal

import pytest

from packages.analytics.profit import calculate_profit, round_money
from packages.analytics.supplier import simulate_supplier_switch


def test_profit_uses_decimal_and_rounding() -> None:
    result = calculate_profit(Decimal("10.00"), Decimal("3.25"), Decimal("0.50"))
    assert result.gross_profit == Decimal("6.75")
    assert round_money(Decimal("1.005")) == Decimal("1.01")


def test_supplier_scenario_does_not_guarantee_payback() -> None:
    result = simulate_supplier_switch(
        Decimal("10"),
        Decimal("9"),
        Decimal("0"),
        Decimal("1"),
        Decimal("100"),
        Decimal("3"),
        Decimal("100"),
    )
    assert result.payback_months is None


def test_supplier_rejects_invalid_volume() -> None:
    with pytest.raises(ValueError):
        simulate_supplier_switch(
            Decimal("1"),
            Decimal("1"),
            Decimal("0"),
            Decimal("1"),
            Decimal("1"),
            Decimal("1"),
            Decimal("0"),
            Decimal("-1"),
        )
