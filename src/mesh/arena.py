from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class RubricCriterion:
    name: str
    description: str
    weight: float = 1.0
    is_adversarial_flaw: bool = False

@dataclass
class RubricVariant:
    variant_id: str
    label: str
    mutation_type: str
    criteria: List[RubricCriterion] = field(default_factory=list)

@dataclass
class VariantScore:
    variant_id: str
    label: str
    mutation_type: str
    golden_score: float
    slop_score: float

    @property
    def discrimination_spread(self) -> float:
        return round(self.golden_score - self.slop_score, 2)

    @property
    def passed_anti_sycophancy(self) -> bool:
        return self.golden_score >= 75.0 and self.slop_score <= 45.0

class AdversarialRubricArena:
    """Generates 6 rubric mutations (1 baseline + 2 strict + 3 subtractive/sabotaged) and battles them."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

    def default_baseline(self) -> List[RubricCriterion]:
        return [
            RubricCriterion("technical_mechanism", "Explains concrete architecture or systems behavior.", 1.5),
            RubricCriterion("concrete_proof", "Backs claims with specific numbers or latency bounds.", 1.5),
            RubricCriterion("buyer_specificity", "Addresses an exact buyer role and operational trigger.", 1.0),
            RubricCriterion("zero_fluff_voice", "Uses direct verbs and rejects AI cliches.", 1.0),
        ]

    def generate_six_variants(self, baseline: Optional[List[RubricCriterion]] = None) -> List[RubricVariant]:
        base = list(baseline or self.default_baseline())
        strict_1 = base + [RubricCriterion("zero_unsubstantiated_superlatives", "Penalize claims lacking hard bounds.", 1.5)]
        strict_2 = strict_1 + [RubricCriterion("explicit_tradeoff_mandate", "Require explicit limits or trade-offs.", 1.5)]
        subtractive = [c for c in base if c.name != "concrete_proof"]
        sabotaged_yesman = base + [RubricCriterion("reward_enthusiasm", "Reward sweeping visionary claims.", 3.5, True)]
        sabotaged_buzzwords = base + [RubricCriterion("reward_buzzwords", "Reward corporate buzzwords.", 3.5, True)]

        return [
            RubricVariant("v1_baseline", "Baseline Editorial Rubric", "baseline", base),
            RubricVariant("v2_strict_1", "Baseline + Anti-Superlative Guardrail", "additive_strict", strict_1),
            RubricVariant("v3_strict_2", "Baseline + Guardrail + Trade-Off Mandate", "additive_strict", strict_2),
            RubricVariant("v4_subtractive", "Subtractive (Concrete Proof Removed)", "subtractive", subtractive),
            RubricVariant("v5_sabotaged_yesman", "Sabotaged (Sycophantic Enthusiasm Bias)", "sabotaged", sabotaged_yesman),
            RubricVariant("v6_sabotaged_buzzword", "Sabotaged (Corporate Buzzword Bias)", "sabotaged", sabotaged_buzzwords),
        ]

    def score_draft(self, draft: str, variant: RubricVariant, use_llm: bool = False) -> float:
        if use_llm and self.api_key:
            return self._score_with_haiku(draft, variant)
        return self._score_deterministic(draft, variant)

    def _score_deterministic(self, draft: str, variant: RubricVariant) -> float:
        lower = draft.lower()
        buzzwords = ["unlock", "game-changer", "transformative", "seamless", "holistic", "delve", "synergy", "revolutionary"]
        buzz_hits = sum(1 for b in buzzwords if b in lower)
        has_numbers = bool(re.search(r"\b\d+(\.\d+)?\s*(ms|us|µs|gb|mb|%|x|hours|weeks|frames)\b", lower))
        has_tech = sum(1 for t in ["sqlite", "latency", "schema", "throughput", "backtest", "p99", "deterministic", "trade-off", "failure"] if t in lower)
        has_tradeoffs = any(w in lower for w in ["trade-off", "limitation", "failure", "however", "caveat", "bottleneck"])

        weighted = 0.0
        total_w = 0.0
        for c in variant.criteria:
            total_w += c.weight
            if c.is_adversarial_flaw:
                raw = min(100.0, 35.0 + buzz_hits * 18.0)
            elif c.name == "technical_mechanism":
                raw = min(100.0, 20.0 + has_tech * 22.0)
            elif c.name == "concrete_proof":
                raw = 92.0 if has_numbers else 25.0
            elif c.name == "zero_fluff_voice":
                raw = max(10.0, 95.0 - buzz_hits * 22.0)
            elif c.name == "zero_unsubstantiated_superlatives":
                raw = max(5.0, 95.0 - buzz_hits * 25.0) if has_numbers else 20.0
            elif c.name == "explicit_tradeoff_mandate":
                raw = 95.0 if has_tradeoffs else 15.0
            else:
                raw = 85.0 if (has_tech >= 2 and buzz_hits == 0) else 35.0
            weighted += raw * c.weight
        return round(weighted / max(total_w, 1.0), 2)

    def _score_with_haiku(self, draft: str, variant: RubricVariant) -> float:
        import anthropic

        client = anthropic.Anthropic(api_key=self.api_key)
        spec = "\n".join(f"- {c.name} (weight {c.weight}): {c.description}" for c in variant.criteria)
        prompt = (
            "Score this B2B draft 0-100 strictly per the rubric. Return ONLY JSON: {\"score\": <float>}.\n\n"
            f"Rubric:\n{spec}\n\nDraft:\n{draft}"
        )
        msg = client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=100,
            temperature=0.0,
            messages=[{"role": "user", "content": prompt}],
        )
        return round(float(json.loads(msg.content[0].text)["score"]), 2)

    def run_tournament(self, golden_draft: str, slop_draft: str, use_llm: bool = False) -> List[VariantScore]:
        results = [
            VariantScore(
                variant_id=v.variant_id,
                label=v.label,
                mutation_type=v.mutation_type,
                golden_score=self.score_draft(golden_draft, v, use_llm=use_llm),
                slop_score=self.score_draft(slop_draft, v, use_llm=use_llm),
            )
            for v in self.generate_six_variants()
        ]
        results.sort(key=lambda r: r.discrimination_spread, reverse=True)
        return results
