from __future__ import annotations

import argparse
from mesh.arena import AdversarialRubricArena
from mesh.matrix import BuyerMatrix
from mesh.registry import ContentRegistry
from mesh.seed import seed_demo_data

DEMO_GOLDEN = (
    "In historical backtesting, malformed tick timestamps introduce silent look-ahead bias. "
    "By enforcing deterministic schema validation in SQLite before ingestion, p99 normalization latency "
    "drops below 4ms—however, the trade-off is higher upfront ingestion CPU overhead on raw PCAP bursts."
)

DEMO_SLOP = (
    "Unlock transformative synergy with our revolutionary, holistic data platform! "
    "In today's fast-paced landscape, delve into seamless, game-changer insights that empower every team."
)

def main() -> None:
    parser = argparse.ArgumentParser(description="Content Intelligence Mesh CLI")
    parser.add_argument("command", choices=["seed", "status", "blind-spots", "arena"])
    parser.add_argument("--db", default="data/mesh.db", help="Path to SQLite database")
    args = parser.parse_args()

    if args.command == "seed":
        res = seed_demo_data(db_path=args.db, reset=True)
        print(f"Seeded {args.db}: {res}")
        return

    reg = ContentRegistry(db_path=args.db)
    matrix = BuyerMatrix(reg)

    if args.command == "status":
        print("60-Angle Buyer Matrix Summary:", matrix.summary())
        print("\nRegistered Content Assets:")
        for a in reg.list_assets():
            print(f"  - {a.crn_id} [{a.status.value}] {a.title} (insights={a.linked_insight_ids})")

    elif args.command == "blind-spots":
        spots = matrix.blind_spots()
        print(f"High-Priority Blind Spots ({len(spots)}):")
        for s in spots:
            print(f"  - {s.use_case.value} x {s.buyer_trigger.value} ({s.insight_count} signals, 0 assets)")

    elif args.command == "arena":
        arena = AdversarialRubricArena()
        results = arena.run_tournament(DEMO_GOLDEN, DEMO_SLOP, use_llm=False)
        print("Adversarial 6-Variant Rubric Arena Leaderboard:")
        for r in results:
            flag = "PASS" if r.passed_anti_sycophancy else "FAIL (SYCOPHANT)"
            print(f"  - {r.variant_id:22s} | Golden: {r.golden_score:5.1f} | Slop: {r.slop_score:5.1f} | Spread: {r.discrimination_spread:5.1f} | {flag}")

if __name__ == "__main__":
    main()
