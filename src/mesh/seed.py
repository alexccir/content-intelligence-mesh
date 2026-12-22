from pathlib import Path
from mesh.models import (
    AssetStatus, AuditReceipt, BuyerEmotion, BuyerTrigger,
    BuyingPersona, ContentAsset, InsightRecord, UseCase,
)
from mesh.receipts import ReceiptLedger
from mesh.registry import ContentRegistry

INSIGHTS = [
    ("sales_call", "Quant researchers lose 12 hrs/wk normalizing exchange timestamps.", "Manual normalization delays backtests.", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.ENGINEERING_VELOCITY, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.VELOCITY_FRUSTRATION),
    ("support_ticket", "On-call engineers got paged twice at market open from feed drops.", "Packet loss causes 3am alerts.", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.ON_CALL_BURDEN, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.OUTAGE_ANXIETY),
    ("eng_rfc", "Compiling SEC Rule 606 logs takes three engineers two full weeks.", "Manual audit logs create compliance risk.", UseCase.COMPLIANCE_AUDIT, BuyerTrigger.REGULATORY_RISK, BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS),
    ("sales_call", "Cloud egress fees on raw PCAP storage doubled our Q3 data bill.", "Uncompressed storage erodes margins.", UseCase.COST_OPTIMIZATION, BuyerTrigger.MARGIN_PROTECTION, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE),
    ("sales_call", "CTO wants to consolidate three legacy market-data vendors into one API.", "Multi-vendor feeds bloat maintenance.", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.VENDOR_CONSOLIDATION, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.TOOL_SPRAWL_FATIGUE),
    ("support_ticket", "Tail latency spikes above 800us during FOMC announcements.", "Unpredictable p99 hurts execution.", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.LATENCY_SLA, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.OUTAGE_ANXIETY),
    ("eng_rfc", "Replaying 5 years of OPRA options data requires 40 temporary Spark nodes.", "Compute overhead makes backtests pricey.", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.TOTAL_COST_OWNERSHIP, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE),
    ("sales_call", "Security review blocked our last vendor over missing access receipts.", "Missing lineage fails InfoSec posture.", UseCase.COMPLIANCE_AUDIT, BuyerTrigger.SECURITY_POSTURE, BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS),
    ("sales_call", "Migrating off legacy C++ handlers looked like a 6-month rewrite.", "Migration friction stalls upgrades.", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.MIGRATION_FRICTION, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.TOOL_SPRAWL_FATIGUE),
    ("eng_rfc", "Out-of-order sequence numbers corrupted two weeks of alpha training.", "Unchecked gaps cause look-ahead bias.", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.DATA_ACCURACY, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.VELOCITY_FRUSTRATION),
    ("sales_call", "Building an in-house market data lake burned $450k in DevOps headcount.", "In-house storage diverts senior quants.", UseCase.COST_OPTIMIZATION, BuyerTrigger.BUILD_VS_BUY, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE),
    ("support_ticket", "Headcount freeze until Q3—we need automation to handle 3x symbols.", "Small infra teams face 3x symbol growth.", UseCase.COST_OPTIMIZATION, BuyerTrigger.HEADCOUNT_LEVERAGE, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.MARGIN_PRESSURE),
    ("eng_rfc", "Zero-DTE options volume tripled and choked our existing ring buffer.", "Volume spikes expose buffer bottlenecks.", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.SCALABILITY_HEADROOM, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.OUTAGE_ANXIETY),
    ("sales_call", "Board wants monthly unit-economics visibility on spend per trading desk.", "Opaque pricing blocks desk attribution.", UseCase.COST_OPTIMIZATION, BuyerTrigger.EXECUTIVE_VISIBILITY, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE),
    ("eng_rfc", "FINRA asked for nanosecond order book reconstruction within 48 hours.", "Slow replay threatens regulatory SLAs.", UseCase.COMPLIANCE_AUDIT, BuyerTrigger.DATA_ACCURACY, BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS),
    ("sales_call", "Quants spend more time fighting S3 parquet partitions than testing alpha.", "Clunky storage slows research speed.", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.HEADCOUNT_LEVERAGE, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.VELOCITY_FRUSTRATION),
    ("sales_call", "Need a build-vs-buy TCO model before our VP signs off on replacing our tick plant.", "Lack of TCO model delays procurement.", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.BUILD_VS_BUY, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE),
    ("eng_rfc", "How do we guarantee zero data leakage across multi-tenant quant pods?", "Tenant isolation needed for external pods.", UseCase.COMPLIANCE_AUDIT, BuyerTrigger.INFRASTRUCTURE_RELIABILITY, BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS),
]

ASSETS = [
    ("Eliminating Timestamp Normalization in Python Backtests", "Pre-aligned nanosecond schemas cut 12+ hrs/wk of Pandas cleanup (4ms p99 on 10M ticks). Repurpose hook: 5-slide carousel comparing messy CSV joins vs 1-line Python query.", "technical_deep_dive", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.ENGINEERING_VELOCITY, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.VELOCITY_FRUSTRATION, AssetStatus.PUBLISHED, 0),
    ("Zero-Drop Tick Ingestion: Stopping Market-Open On-Call Pages", "Lock-free ring buffers prevent packet loss at 1.2M msgs/sec during 9:30 AM ET spikes. Repurpose hook: Slack snippet for SEs handling prospect outage post-mortems.", "architecture_guide", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.ON_CALL_BURDEN, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.OUTAGE_ANXIETY, AssetStatus.PUBLISHED, 1),
    ("Deterministic Audit Trails for SEC Rule 606 & MiFID II Replay", "Reconstruct exact order book states with cryptographic receipts in <10 mins vs 2 weeks. Repurpose hook: Compliance checklist PDF for Chief Risk Officers.", "compliance_brief", UseCase.COMPLIANCE_AUDIT, BuyerTrigger.REGULATORY_RISK, BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS, AssetStatus.PUBLISHED, 2),
    ("Cutting Historical Market Data Storage Costs by 62%", "Benchmarks Zstd binary schemas vs raw PCAP on AWS S3, cutting egress and storage spend 62%. Repurpose hook: CFO ROI table for sales follow-ups.", "benchmark_report", UseCase.COST_OPTIMIZATION, BuyerTrigger.MARGIN_PROTECTION, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE, AssetStatus.PUBLISHED, 3),
    ("Replacing Fragmented Market Data Feeds With a Single Schema", "Playbook for CTOs consolidating 3+ regional feeds into one unified schema without strategy rewrites. Repurpose hook: Before/after architecture diagram.", "migration_guide", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.VENDOR_CONSOLIDATION, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.TOOL_SPRAWL_FATIGUE, AssetStatus.REVIEW, 4),
    ("Sub-100 Microsecond Tail Latency During FOMC Announcements", "Measures p99.9 jitter across macro spikes and explains kernel-bypass vs socket trade-offs. Repurpose hook: Benchmark chart post for HFT engineers.", "benchmark_report", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.LATENCY_SLA, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.OUTAGE_ANXIETY, AssetStatus.PUBLISHED, 5),
    ("Replaying 5 Years of OPRA Options Without a 40-Node Spark Cluster", "Streams compressed tick slices into local Rust/Python workers, cutting compute bills 78%. Repurpose hook: Code snippet + cost comparison post.", "technical_deep_dive", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.TOTAL_COST_OWNERSHIP, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE, AssetStatus.DRAFTING, 6),
    ("Immutable Data Lineage for Enterprise Security Reviews", "Shows how deterministic access receipts and checksums pass Tier-1 bank InfoSec audits on first review. Repurpose hook: Pre-filled security FAQ block for Slack.", "compliance_brief", UseCase.COMPLIANCE_AUDIT, BuyerTrigger.SECURITY_POSTURE, BuyingPersona.COMPLIANCE_SECURITY, BuyerEmotion.AUDIT_DEFENSIVENESS, AssetStatus.REVIEW, 7),
    ("Zero-Rewrite Migration From Legacy C++ Feed Handlers to Python", "Walks eng leads through running a shadow adapter for 14 days before cutting over legacy handlers. Repurpose hook: 14-day migration timeline graphic.", "migration_guide", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.MIGRATION_FRICTION, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.TOOL_SPRAWL_FATIGUE, AssetStatus.PUBLISHED, 8),
    ("Catching Silent Exchange Sequence Gaps Before Alpha Training", "Automated sequence-number validation prevents silent look-ahead bias in ML pipelines. Repurpose hook: Copy-paste Python assertion snippet.", "technical_deep_dive", UseCase.HISTORICAL_BACKTESTING, BuyerTrigger.DATA_ACCURACY, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.VELOCITY_FRUSTRATION, AssetStatus.PUBLISHED, 9),
    ("The Hidden $450k Tax of In-House Tick Data Lakes", "Breaks down DevOps maintenance, exchange protocol churn, and egress costs of DIY tick storage. Repurpose hook: Executive bullets for CFO calls.", "executive_brief", UseCase.COST_OPTIMIZATION, BuyerTrigger.BUILD_VS_BUY, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE, AssetStatus.DRAFTING, 10),
    ("Scaling to 3x Symbol Volume Under an Engineering Headcount Freeze", "How lean infra teams automate schema evolution and symbol onboarding without adding on-call load. Repurpose hook: Pull quote for VP Eng outreach.", "architecture_guide", UseCase.COST_OPTIMIZATION, BuyerTrigger.HEADCOUNT_LEVERAGE, BuyingPersona.VP_ENGINEERING_CTO, BuyerEmotion.MARGIN_PRESSURE, AssetStatus.IDEA, 11),
    ("Handling Zero-DTE Options Burst Volume Without Buffer Overruns", "Dynamic backpressure and memory-mapped buffers during record options volume days. Repurpose hook: Flamegraph visual + 3 engineering takeaways.", "technical_deep_dive", UseCase.LOW_LATENCY_INGESTION, BuyerTrigger.SCALABILITY_HEADROOM, BuyingPersona.QUANT_OR_STAFF_ENG, BuyerEmotion.OUTAGE_ANXIETY, AssetStatus.REVIEW, 12),
    ("Desk-Level Market Data Cost Attribution for Trading Leadership", "Metered API usage tags map data spend directly to desk P&L every month. Repurpose hook: Sample monthly usage attribution table.", "executive_brief", UseCase.COST_OPTIMIZATION, BuyerTrigger.EXECUTIVE_VISIBILITY, BuyingPersona.CFO_FINOPS, BuyerEmotion.MARGIN_PRESSURE, AssetStatus.IDEA, 13),
]

def seed_demo_data(db_path: str | Path = "data/mesh.db", reset: bool = True) -> dict[str, int]:
    path = Path(db_path)
    if reset and path.exists():
        path.unlink()
    reg = ContentRegistry(db_path=path)
    ledger = ReceiptLedger(reg)
    created = [reg.add_insight(InsightRecord(source_type=s, raw_quote=q, core_pain=p, use_case=u, buyer_trigger=b, persona=pe, buyer_emotion=em)) for s, q, p, u, b, pe, em in INSIGHTS]
    for title, summary, atype, uc, bt, pe, em, status, idx in ASSETS:
        asset = reg.create_asset(ContentAsset(title=title, summary=summary, asset_type=atype, use_case=uc, buyer_trigger=bt, persona=pe, buyer_emotion=em, status=status))
        ledger.record(AuditReceipt(crn_id=asset.crn_id, insight_id=created[idx].insight_id, action="shaped_thesis", notes=f"Seeded from {created[idx].source_type}."))
    return {"insights": len(created), "assets": len(ASSETS), "receipts": len(ASSETS)}

if __name__ == "__main__":
    print(f"Seeded demo mesh: {seed_demo_data()}")
