from __future__ import annotations

from pathlib import Path

from mesh.models import (
    AssetStatus,
    AuditReceipt,
    BuyerEmotion,
    BuyerTrigger,
    BuyingPersona,
    ContentAsset,
    InsightRecord,
    UseCase,
)
from mesh.receipts import ReceiptLedger
from mesh.registry import ContentRegistry

def seed_demo_data(db_path: str | Path = "data/mesh.db", reset: bool = True) -> dict[str, int]:
    path = Path(db_path)
    if reset and path.exists():
        path.unlink()

    reg = ContentRegistry(db_path=path)
    ledger = ReceiptLedger(reg)

    insights_data = [
        ("sales_call", "Quant researchers lose 12 hours a week normalizing inconsistent exchange timestamps.",
         "Manual timestamp normalization delays strategy backtesting.",
         UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.ENGINEERING_VELOCITY,
         BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.VELOCITY_FRUSTRATION),
        ("support_ticket", "Our on-call engineers got paged twice during market open due to feed packet drops.",
         "Packet loss during peak market volatility triggers 3am on-call alerts.",
         UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.ON_CALL_BURDEN,
         BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.OUTAGE_ANXIETY),
        ("eng_rfc", "Compiling SEC Rule 606 execution quality logs takes three engineers two full weeks.",
         "Manual audit log reconstruction creates regulatory compliance risk.",
         UseCase.COMPLIANCE_AUDIT, BuyerTrigger.REGULATORY_RISK,
         BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS),
        ("sales_call", "Cloud egress fees on raw PCAP storage doubled our Q3 market data infrastructure bill.",
         "Uncompressed historical storage erodes trading desk margins.",
         UseCase.COST_OPTIMIZATION, BuyerTrigger.MARGIN_PROTECTION,
         BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE),
        ("sales_call", "Our CTO wants to consolidate three legacy market-data vendors into one deterministic API.",
         "Multi-vendor feed fragmentation increases maintenance overhead.",
         UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.VENDOR_CONSOLIDATION,
         BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.TOOL_SPRAWL_FATIGUE),
        ("support_ticket", "Tail latency spikes above 800 microseconds during FOMC announcements.",
         "Unpredictable p99 latency degrades execution quality.",
         UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.LATENCY_SLA,
         BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.OUTAGE_ANXIETY),
        ("eng_rfc", "Replaying 5 years of OPRA options data requires spinning up 40 temporary Spark nodes.",
         "Heavy compute overhead makes multi-year backtests prohibitively expensive.",
         UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.TOTAL_COST_OWNERSHIP,
         BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE),
        ("sales_call", "Security review blocked our last data vendor because they lacked immutable access receipts.",
         "Missing data lineage logs fail enterprise security posture reviews.",
         UseCase.COMPLIANCE_AUDIT, BuyerTrigger.SECURITY_POSTURE,
         BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS),
    ]

    created_insights = [
        reg.add_insight(
            InsightRecord(
                source_type=src,
                raw_quote=quote,
                core_pain=pain,
                use_case=uc,
                buyer_trigger=bt,
                persona=persona,
                buyer_emotion=emotion,
            )
        )
        for src, quote, pain, uc, bt, persona, emotion in insights_data
    ]

    assets_data = [
        ("Eliminating Timestamp Normalization in Python Backtests", "technical_deep_dive",
         UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.ENGINEERING_VELOCITY,
         BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.VELOCITY_FRUSTRATION, AssetStatus.PUBLISHED, [0]),
        ("Zero-Drop Tick Ingestion: Stopping Market-Open On-Call Pages", "architecture_guide",
         UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.ON_CALL_BURDEN,
         BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.OUTAGE_ANXIETY, AssetStatus.PUBLISHED, [1]),
        ("Deterministic Audit Trails for SEC & MiFID II Replay", "compliance_brief",
         UseCase.COMPLIANCE_AUDIT, BuyerTrigger.REGULATORY_RISK,
         BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS, AssetStatus.REVIEW, [2]),
        ("Cutting Historical Market Data Storage Costs by 62%", "benchmark_report",
         UseCase.COST_OPTIMIZATION, BuyerTrigger.MARGIN_PROTECTION,
         BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE, AssetStatus.DRAFTING, [3]),
        ("Replacing Fragmented Market Data Feeds With a Single Schema", "migration_guide",
         UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.VENDOR_CONSOLIDATION,
         BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.TOOL_SPRAWL_FATIGUE, AssetStatus.IDEA, [4]),
    ]

    receipt_count = 0
    for title, atype, uc, bt, persona, emotion, status, ins_indices in assets_data:
        asset = reg.create_asset(
            ContentAsset(
                title=title,
                asset_type=atype,
                use_case=uc,
                buyer_trigger=bt,
                persona=persona,
                buyer_emotion=emotion,
                status=status,
            )
        )
        for idx in ins_indices:
            ledger.record(
                AuditReceipt(
                    crn_id=asset.crn_id,
                    insight_id=created_insights[idx].insight_id,
                    action="shaped_thesis",
                    notes=f"Seeded lineage from {created_insights[idx].source_type}.",
                )
            )
            receipt_count += 1

    return {
        "insights": len(created_insights),
        "assets": len(assets_data),
        "receipts": receipt_count,
    }

if __name__ == "__main__":
    summary = seed_demo_data()
    print(f"Seeded demo mesh: {summary}")
