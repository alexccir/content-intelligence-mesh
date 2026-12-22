from __future__ import annotations

from typing import List
from mesh.models import AuditReceipt
from mesh.registry import ContentRegistry


class ReceiptLedger:
    def __init__(self, registry: ContentRegistry) -> None:
        self.registry = registry

    def record(self, receipt: AuditReceipt) -> AuditReceipt:
        with self.registry._connect() as conn:
            new_id = self.registry._next_id(conn, "RCP")
            receipt.receipt_id = new_id
            conn.execute(
                """
                INSERT INTO audit_receipts (
                    receipt_id, crn_id, insight_id, action, operator, notes, recorded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    receipt.receipt_id,
                    receipt.crn_id,
                    receipt.insight_id,
                    receipt.action,
                    receipt.operator,
                    receipt.notes,
                    receipt.recorded_at,
                ),
            )
        return receipt

    def lineage_for_asset(self, crn_id: str) -> List[AuditReceipt]:
        with self.registry._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM audit_receipts WHERE crn_id = ? ORDER BY receipt_id;",
                (crn_id,),
            ).fetchall()
        return [
            AuditReceipt(
                receipt_id=r["receipt_id"],
                crn_id=r["crn_id"],
                insight_id=r["insight_id"],
                action=r["action"],
                operator=r["operator"],
                notes=r["notes"],
                recorded_at=r["recorded_at"],
            )
            for r in rows
        ]
