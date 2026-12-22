from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class UseCase(str, Enum):
    LOW_LATENCY_INGESTION = "low_latency_ingestion"
    HISTORICAL_BACKTESTING = "historical_backtesting"
    COMPLIANCE_AUDIT = "compliance_audit"
    COST_OPTIMIZATION = "cost_optimization"

class BuyerTrigger(str, Enum):
    MARGIN_PROTECTION = "margin_protection"
    INFRASTRUCTURE_RELIABILITY = "infrastructure_reliability"
    ENGINEERING_VELOCITY = "engineering_velocity"
    VENDOR_CONSOLIDATION = "vendor_consolidation"
    REGULATORY_RISK = "regulatory_risk"
    LATENCY_SLA = "latency_sla"
    HEADCOUNT_LEVERAGE = "headcount_leverage"
    MIGRATION_FRICTION = "migration_friction"
    TOTAL_COST_OWNERSHIP = "total_cost_ownership"
    DATA_ACCURACY = "data_accuracy"
    BUILD_VS_BUY = "build_vs_buy"
    ON_CALL_BURDEN = "on_call_burden"
    SECURITY_POSTURE = "security_posture"
    SCALABILITY_HEADROOM = "scalability_headroom"
    EXECUTIVE_VISIBILITY = "executive_visibility"

class BuyingPersona(str, Enum):
    QUANT_OR_STAFF_ENG = "quant_or_staff_engineer"
    VP_ENGINEERING_CTO = "vp_engineering_cto"
    CFO_FINOPS = "cfo_finops"
    COMPLIANCE_SECURITY = "compliance_security"

class BuyerEmotion(str, Enum):
    OUTAGE_ANXIETY = "outage_anxiety"
    TOOL_SPRAWL_FATIGUE = "tool_sprawl_fatigue"
    MARGIN_PRESSURE = "margin_pressure"
    AUDIT_DEFENSIVENESS = "audit_defensiveness"
    VELOCITY_FRUSTRATION = "velocity_frustration"

class AssetStatus(str, Enum):
    IDEA = "idea"
    DRAFTING = "drafting"
    REVIEW = "review"
    PUBLISHED = "published"

class InsightRecord(BaseModel):
    insight_id: Optional[str] = None
    source_type: str = Field(..., description="e.g., sales_call, support_ticket, eng_rfc")
    raw_quote: str = Field(..., min_length=5)
    core_pain: str = Field(..., min_length=5)
    use_case: UseCase
    buyer_trigger: BuyerTrigger
    persona: BuyingPersona = BuyingPersona.QUANT_OR_STAFF_ENG
    buyer_emotion: BuyerEmotion = BuyerEmotion.VELOCITY_FRUSTRATION
    confidence_score: float = Field(default=0.85, ge=0.0, le=1.0)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ContentAsset(BaseModel):
    crn_id: Optional[str] = None
    title: str = Field(..., min_length=3)
    summary: str = Field(default="", description="Repurpose-ready executive summary, proof points, and hooks.")
    asset_type: str = Field(..., description="e.g., technical_deep_dive, architecture_guide, benchmark")
    use_case: UseCase
    buyer_trigger: BuyerTrigger
    persona: BuyingPersona = BuyingPersona.QUANT_OR_STAFF_ENG
    buyer_emotion: BuyerEmotion = BuyerEmotion.VELOCITY_FRUSTRATION
    status: AssetStatus = AssetStatus.IDEA
    linked_insight_ids: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class AuditReceipt(BaseModel):
    receipt_id: Optional[str] = None
    crn_id: str
    insight_id: str
    action: str = Field(..., description="e.g., cited_in_draft, shaped_thesis, validated_claim")
    operator: str = Field(default="human_conductor")
    notes: str = ""
    recorded_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
