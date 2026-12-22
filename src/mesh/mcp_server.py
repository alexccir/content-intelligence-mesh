from __future__ import annotations

import json
import os
from typing import Any, Dict, List

from mcp.server.mcpserver import MCPServer

from mesh.matrix import BuyerMatrix
from mesh.models import AssetStatus, BuyerTrigger, ContentAsset, UseCase
from mesh.receipts import ReceiptLedger
from mesh.registry import ContentRegistry

DB_PATH = os.getenv("MESH_DB_PATH", "data/mesh.db")
mcp = MCPServer("content-intelligence-mesh")


def _services() -> tuple[ContentRegistry, BuyerMatrix, ReceiptLedger]:
    reg = ContentRegistry(db_path=os.getenv("MESH_DB_PATH", DB_PATH))
    return reg, BuyerMatrix(reg), ReceiptLedger(reg)


@mcp.tool()
def matrix_summary() -> Dict[str, int]:
    """Return high-level coverage statistics across all 60 buyer angles."""
    _, matrix, _ = _services()
    return matrix.summary()


@mcp.tool()
def query_blind_spots() -> List[Dict[str, Any]]:
    """Return high-priority buyer angles where customer signals exist but zero content assets are mapped."""
    _, matrix, _ = _services()
    return [
        {
            "use_case": cell.use_case.value,
            "buyer_trigger": cell.buyer_trigger.value,
            "insight_count": cell.insight_count,
            "asset_count": cell.asset_count,
        }
        for cell in matrix.blind_spots()
    ]


@mcp.tool()
def create_content_asset(
    title: str,
    asset_type: str,
    use_case: str,
    buyer_trigger: str,
    status: str = "idea",
) -> str:
    """Create a new atomic CRN-ID content asset in the registry."""
    reg, _, _ = _services()
    asset = reg.create_asset(
        ContentAsset(
            title=title,
            asset_type=asset_type,
            use_case=UseCase(use_case),
            buyer_trigger=BuyerTrigger(buyer_trigger),
            status=AssetStatus(status),
        )
    )
    return json.dumps(asset.model_dump(), indent=2)


@mcp.tool()
def get_asset_lineage(crn_id: str) -> Dict[str, Any]:
    """Retrieve a content asset and its full deterministic audit receipt lineage."""
    reg, _, ledger = _services()
    asset = reg.get_asset(crn_id)
    if not asset:
        return {"error": f"Asset {crn_id} not found"}
    receipts = [r.model_dump() for r in ledger.lineage_for_asset(crn_id)]
    return {"asset": asset.model_dump(), "receipts": receipts}


if __name__ == "__main__":
    mcp.run()
