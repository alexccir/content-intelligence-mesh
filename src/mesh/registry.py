from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import List, Optional

from mesh.models import (
    AssetStatus,
    BuyerEmotion,
    BuyerTrigger,
    BuyingPersona,
    ContentAsset,
    InsightRecord,
    UseCase,
)

class ContentRegistry:
    def __init__(self, db_path: str | Path = "data/mesh.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS sequences (
                    prefix TEXT PRIMARY KEY,
                    last_val INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS insights (
                    insight_id TEXT PRIMARY KEY,
                    source_type TEXT NOT NULL,
                    raw_quote TEXT NOT NULL,
                    core_pain TEXT NOT NULL,
                    use_case TEXT NOT NULL,
                    buyer_trigger TEXT NOT NULL,
                    persona TEXT NOT NULL,
                    buyer_emotion TEXT NOT NULL,
                    confidence_score REAL NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS assets (
                    crn_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    summary TEXT NOT NULL DEFAULT '',
                    asset_type TEXT NOT NULL,
                    use_case TEXT NOT NULL,
                    buyer_trigger TEXT NOT NULL,
                    persona TEXT NOT NULL,
                    buyer_emotion TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_receipts (
                    receipt_id TEXT PRIMARY KEY,
                    crn_id TEXT NOT NULL,
                    insight_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    operator TEXT NOT NULL,
                    notes TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    FOREIGN KEY (crn_id) REFERENCES assets(crn_id),
                    FOREIGN KEY (insight_id) REFERENCES insights(insight_id)
                );
                """
            )

    def _next_id(self, conn: sqlite3.Connection, prefix: str) -> str:
        conn.execute(
            "INSERT INTO sequences (prefix, last_val) VALUES (?, 0) ON CONFLICT(prefix) DO NOTHING;",
            (prefix,),
        )
        conn.execute(
            "UPDATE sequences SET last_val = last_val + 1 WHERE prefix = ?;",
            (prefix,),
        )
        row = conn.execute("SELECT last_val FROM sequences WHERE prefix = ?;", (prefix,)).fetchone()
        return f"{prefix}-{row['last_val']:03d}"

    def add_insight(self, insight: InsightRecord) -> InsightRecord:
        with self._connect() as conn:
            new_id = self._next_id(conn, "INS")
            insight.insight_id = new_id
            conn.execute(
                """
                INSERT INTO insights (
                    insight_id, source_type, raw_quote, core_pain,
                    use_case, buyer_trigger, persona, buyer_emotion, confidence_score, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    insight.insight_id,
                    insight.source_type,
                    insight.raw_quote,
                    insight.core_pain,
                    insight.use_case.value,
                    insight.buyer_trigger.value,
                    insight.persona.value,
                    insight.buyer_emotion.value,
                    insight.confidence_score,
                    insight.created_at,
                ),
            )
        return insight

    def create_asset(self, asset: ContentAsset) -> ContentAsset:
        with self._connect() as conn:
            new_id = self._next_id(conn, "CRN")
            asset.crn_id = new_id
            conn.execute(
                """
                INSERT INTO assets (
                    crn_id, title, summary, asset_type, use_case, buyer_trigger,
                    persona, buyer_emotion, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    asset.crn_id,
                    asset.title,
                    asset.summary,
                    asset.asset_type,
                    asset.use_case.value,
                    asset.buyer_trigger.value,
                    asset.persona.value,
                    asset.buyer_emotion.value,
                    asset.status.value,
                    asset.created_at,
                ),
            )
        return asset

    def get_asset(self, crn_id: str) -> Optional[ContentAsset]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM assets WHERE crn_id = ?;", (crn_id,)).fetchone()
            if not row:
                return None
            links = conn.execute(
                "SELECT DISTINCT insight_id FROM audit_receipts WHERE crn_id = ? ORDER BY insight_id;",
                (crn_id,),
            ).fetchall()
            return ContentAsset(
                crn_id=row["crn_id"],
                title=row["title"],
                summary=row["summary"],
                asset_type=row["asset_type"],
                use_case=UseCase(row["use_case"]),
                buyer_trigger=BuyerTrigger(row["buyer_trigger"]),
                persona=BuyingPersona(row["persona"]),
                buyer_emotion=BuyerEmotion(row["buyer_emotion"]),
                status=AssetStatus(row["status"]),
                linked_insight_ids=[r["insight_id"] for r in links],
                created_at=row["created_at"],
            )

    def list_assets(self) -> List[ContentAsset]:
        with self._connect() as conn:
            rows = conn.execute("SELECT crn_id FROM assets ORDER BY crn_id;").fetchall()
        return [asset for r in rows if (asset := self.get_asset(r["crn_id"])) is not None]
