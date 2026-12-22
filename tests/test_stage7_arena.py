from mesh.arena import AdversarialRubricArena

GOLDEN_DRAFT = (
    "In historical backtesting, malformed tick timestamps introduce silent look-ahead bias. "
    "By enforcing deterministic schema validation in SQLite before ingestion, p99 normalization latency "
    "drops below 4ms—however, the trade-off is higher upfront ingestion CPU overhead on raw PCAP bursts."
)

SLOP_DRAFT = (
    "Unlock transformative synergy with our revolutionary, holistic data platform! "
    "In today's fast-paced landscape, delve into seamless, game-changer insights that empower every team."
)

def test_six_variant_adversarial_arena():
    arena = AdversarialRubricArena(api_key=None)
    variants = arena.generate_six_variants()
    assert len(variants) == 6

    leaderboard = arena.run_tournament(GOLDEN_DRAFT, SLOP_DRAFT, use_llm=False)
    assert len(leaderboard) == 6
    assert leaderboard[0].variant_id == "v3_strict_2"
    assert leaderboard[0].passed_anti_sycophancy is True
    assert leaderboard[0].discrimination_spread > 60.0

    sabotaged = [r for r in leaderboard if r.mutation_type == "sabotaged"]
    assert len(sabotaged) == 2
    for s in sabotaged:
        assert s.passed_anti_sycophancy is False
        assert s.slop_score > 50.0
