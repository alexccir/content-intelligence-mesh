import json
import os
from mesh.ingest import SignalIngestor
from mesh.mcp_server import create_content_asset, get_asset_lineage, matrix_summary, query_blind_spots
from mesh.models import AuditReceipt
from mesh.receipts import ReceiptLedger
from mesh.registry import ContentRegistry


def test_mcp_tools_end_to_end(tmp_path, monkeypatch):
    db_file = str(tmp_path / "mcp_test.db")
    monkeypatch.setenv("MESH_DB_PATH", db_file)

    reg = ContentRegistry(db_path=db_file)
    ingestor = SignalIngestor(reg, api_key=None)
    ledger = ReceiptLedger(reg)

    ins = ingestor.ingest_from_text(
        "Compliance audit logs take 3 weeks to compile manually.",
        source_type="sales_call",
    )

    spots = query_blind_spots()
    assert len(spots) == 1
    assert spots[0]["use_case"] == "compliance_audit"

    created_raw = create_content_asset(
        title="Automated SOC 2 Audit Trails for Market Data Feeds",
        asset_type="compliance_brief",
        use_case="compliance_audit",
        buyer_trigger="regulatory_risk",
        status="drafting",
    )
    created = json.loads(created_raw)
    assert created["con_id"] == "CON-001"

    ledger.record(
        AuditReceipt(
            con_id="CON-001",
            insight_id=ins.insight_id,
            action="shaped_thesis",
            notes="Verified via MCP tool test.",
        )
    )

    lineage = get_asset_lineage("CON-001")
    assert lineage["asset"]["con_id"] == "CON-001"
    assert len(lineage["receipts"]) == 1
    assert matrix_summary()["high_priority_blind_spots"] == 0
