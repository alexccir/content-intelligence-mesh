from __future__ import annotations

import json
import os
from typing import Optional

from mesh.models import BuyerTrigger, InsightRecord, UseCase
from mesh.registry import ContentRegistry


class SignalIngestor:
    """Extracts structured InsightRecords from raw customer calls, tickets, or notes."""

    def __init__(self, registry: ContentRegistry, api_key: Optional[str] = None) -> None:
        self.registry = registry
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

    def ingest_structured(
        self,
        source_type: str,
        raw_quote: str,
        core_pain: str,
        use_case: UseCase,
        buyer_trigger: BuyerTrigger,
        confidence_score: float = 0.85,
    ) -> InsightRecord:
        record = InsightRecord(
            source_type=source_type,
            raw_quote=raw_quote,
            core_pain=core_pain,
            use_case=use_case,
            buyer_trigger=buyer_trigger,
            confidence_score=confidence_score,
        )
        return self.registry.add_insight(record)

    def ingest_from_text(self, raw_text: str, source_type: str = "sales_call") -> InsightRecord:
        """Uses Claude Haiku if ANTHROPIC_API_KEY is configured; falls back to rule-based extraction."""
        if not self.api_key:
            return self._fallback_extract(raw_text, source_type)

        import anthropic

        client = anthropic.Anthropic(api_key=self.api_key)
        use_cases = [u.value for u in UseCase]
        triggers = [t.value for t in BuyerTrigger]

        prompt = (
            "Extract one structured B2B product insight from the raw text below. "
            "Return ONLY valid JSON with keys: raw_quote, core_pain, use_case, buyer_trigger, confidence_score.\n"
            f"Allowed use_case values: {use_cases}\n"
            f"Allowed buyer_trigger values: {triggers}\n\n"
            f"Raw text:\n{raw_text}"
        )

        msg = client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=300,
            temperature=0.0,
            messages=[{"role": "user", "content": prompt}],
        )
        data = json.loads(msg.content[0].text)
        return self.ingest_structured(
            source_type=source_type,
            raw_quote=data["raw_quote"],
            core_pain=data["core_pain"],
            use_case=UseCase(data["use_case"]),
            buyer_trigger=BuyerTrigger(data["buyer_trigger"]),
            confidence_score=float(data.get("confidence_score", 0.85)),
        )

    def _fallback_extract(self, raw_text: str, source_type: str) -> InsightRecord:
        lower = raw_text.lower()
        if "latency" in lower or "real-time" in lower or "feed" in lower:
            uc = UseCase.LOW_LATENCY_INGESTION
        elif "audit" in lower or "compliance" in lower or "regulat" in lower:
            uc = UseCase.COMPLIANCE_AUDIT
        elif "cost" in lower or "bill" in lower or "expensive" in lower:
            uc = UseCase.COST_OPTIMIZATION
        else:
            uc = UseCase.HISTORICAL_BACKTESTING

        if "margin" in lower or "cost" in lower or "budget" in lower:
            bt = BuyerTrigger.MARGIN_PROTECTION
        elif "on-call" in lower or "paged" in lower or "3am" in lower or "alert" in lower or "break" in lower:
            bt = BuyerTrigger.ON_CALL_BURDEN
        elif "regulat" in lower or "compliance" in lower:
            bt = BuyerTrigger.REGULATORY_RISK
        else:
            bt = BuyerTrigger.ENGINEERING_VELOCITY

        snippet = raw_text.strip()[:240]
        return self.ingest_structured(
            source_type=source_type,
            raw_quote=snippet,
            core_pain=f"Extracted operational bottleneck: {snippet[:100]}",
            use_case=uc,
            buyer_trigger=bt,
            confidence_score=0.75,
        )
