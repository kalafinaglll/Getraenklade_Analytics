from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ForecastResult:
    forecast_quantity: Decimal | None
    method: str
    warning: str | None


def naive_baseline(history: list[Decimal]) -> ForecastResult:
    """Inputs: chronologically ordered demand. Output: last observed demand.

    Formula: forecast[t+1] = demand[t]. Assumptions: observations are ordered and comparable.
    Boundary: empty history is unavailable; no future values are read.
    """

    if not history:
        return ForecastResult(None, "naive_last_observation", "数据不足，退化为规则建议")
    return ForecastResult(history[-1], "naive_last_observation", None)
