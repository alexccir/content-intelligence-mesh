from mesh.models import AssetStatus, AuditReceipt, BuyerTrigger, ContentAsset, InsightRecord, UseCase
from mesh.receipts import ReceiptLedger
from mesh.registry import ContentRegistry


def test_atomic_ids_and_receipt_lineage(tmp_path):
    db_file = tmp_path / "test_mesh.db"
    registry = ContentRegistry(db_path=db_file)
    ledger = ReceiptLedger(registry)

    insight = registry.add_insight(
        InsightRecord(
            source_type="sales_call",
            raw_quote="Our quant team spends 14 hours a week cleaning malformed tick data.",
            core_pain="Manual market data normalization delays backtesting.",
            use_case=UseCase.HISTORICAL_BACKTESTING,
            buyer_trigger=BuyerTrigger.ENGINEERING_VELOCITY,
        )
    )
    assert insight.insight_id == "INS-001"

    asset = registry.create_asset(
        ContentAsset(
            title="Eliminating Tick Normalization Pipelines in Python Backtests",
            asset_type="technical_deep_dive",
            use_case=UseCase.HISTORICAL_BACKTESTING,
            buyer_trigger=BuyerTrigger.ENGINEERING_VELOCITY,
            status=AssetStatus.DRAFTING,
        )
    )
    assert asset.crn_id == "CRN-001"

    receipt = ledger.record(
        AuditReceipt(
            crn_id="CRN-001",
            insight_id="INS-001",
            action="shaped_thesis",
            notes="Direct quant workflow bottleneck from Q4 discovery call.",
        )
    )
    assert receipt.receipt_id == "RCP-001"

    fetched = registry.get_asset("CRN-001")
    assert fetched is not None
    assert fetched.linked_insight_ids == ["INS-001"]
    assert len(ledger.lineage_for_asset("CRN-001")) == 1
