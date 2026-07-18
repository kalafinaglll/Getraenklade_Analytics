from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["ok"]
    database_configured: bool


class ImportPreviewRequest(BaseModel):
    file_type: str = Field(min_length=1)
    rows: list[dict[str, str]]


class ImportPreviewResponse(BaseModel):
    file_type: str
    mapped_fields: dict[str, str]
    row_count: int


class ImportCommitRequest(ImportPreviewRequest):
    organization_id: int = Field(gt=0)
    store_id: int = Field(gt=0)
    mapping_version: str = Field(min_length=1)


class RecommendationResponse(BaseModel):
    category: str
    title: str
    observation: str
    evidence: list[str]
    formula_or_method: str
    assumptions: list[str]
    recommended_action: str
    estimated_impact_low: Decimal | None
    estimated_impact_base: Decimal | None
    estimated_impact_high: Decimal | None
    confidence: Literal["high", "medium", "low"]
    risks: list[str]
    validation_plan: list[str]
    status: Literal["pending", "accepted", "rejected", "snoozed", "executed"]
    generated_at: datetime
    model_version_or_rule_version: str
