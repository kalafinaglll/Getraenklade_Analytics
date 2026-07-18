from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class RecommendationCandidate:
    category: str
    title: str
    observation: str
    evidence: tuple[str, ...]
    formula_or_method: str
    assumptions: tuple[str, ...]
    recommended_action: str
    estimated_impact_low: Decimal | None
    estimated_impact_base: Decimal | None
    estimated_impact_high: Decimal | None
    confidence: str
    risks: tuple[str, ...]
    validation_plan: tuple[str, ...]
    status: str = "pending"
    rule_version: str = "rules-v1"


def low_stock_candidate(
    sku: str, coverage_days: Decimal | None, safety_days: Decimal
) -> RecommendationCandidate | None:
    """Create a pending candidate from facts only; never changes an operational plan."""
    if coverage_days is None or coverage_days >= safety_days:
        return None
    return RecommendationCandidate(
        "inventory",
        f"复核 {sku} 安全库存",
        f"覆盖天数 {coverage_days} 低于安全阈值 {safety_days}",
        (f"coverage_days={coverage_days}",),
        "coverage_days < safety_days",
        ("需求基线可用",),
        "由店长复核补货量和供应商交期",
        None,
        None,
        None,
        "medium",
        ("需求突增可能造成缺货",),
        ("未来 7 天复核实际销量和缺货事件",),
    )
