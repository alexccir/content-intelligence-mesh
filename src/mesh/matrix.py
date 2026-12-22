from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from mesh.models import BuyerTrigger, UseCase
from mesh.registry import ContentRegistry


@dataclass
class MatrixCell:
    use_case: UseCase
    buyer_trigger: BuyerTrigger
    insight_count: int
    asset_count: int

    @property
    def is_blind_spot(self) -> bool:
        """True when customer pain signals exist but zero content assets address this angle."""
        return self.insight_count > 0 and self.asset_count == 0


class BuyerMatrix:
    """4 Use Cases x 15 Buyer Triggers = 60-angle strategic coverage engine."""

    def __init__(self, registry: ContentRegistry) -> None:
        self.registry = registry

    def build_grid(self) -> List[MatrixCell]:
        with self.registry._connect() as conn:
            insight_rows = conn.execute(
                "SELECT use_case, buyer_trigger, COUNT(*) AS cnt FROM insights GROUP BY use_case, buyer_trigger;"
            ).fetchall()
            asset_rows = conn.execute(
                "SELECT use_case, buyer_trigger, COUNT(*) AS cnt FROM assets GROUP BY use_case, buyer_trigger;"
            ).fetchall()

        insight_map: Dict[Tuple[str, str], int] = {
            (r["use_case"], r["buyer_trigger"]): int(r["cnt"]) for r in insight_rows
        }
        asset_map: Dict[Tuple[str, str], int] = {
            (r["use_case"], r["buyer_trigger"]): int(r["cnt"]) for r in asset_rows
        }

        cells: List[MatrixCell] = []
        for uc in UseCase:
            for bt in BuyerTrigger:
                key = (uc.value, bt.value)
                cells.append(
                    MatrixCell(
                        use_case=uc,
                        buyer_trigger=bt,
                        insight_count=insight_map.get(key, 0),
                        asset_count=asset_map.get(key, 0),
                    )
                )
        return cells

    def blind_spots(self) -> List[MatrixCell]:
        return [cell for cell in self.build_grid() if cell.is_blind_spot]

    def summary(self) -> Dict[str, int]:
        grid = self.build_grid()
        covered = sum(1 for c in grid if c.asset_count > 0)
        blind = sum(1 for c in grid if c.is_blind_spot)
        return {
            "total_angles": len(grid),
            "covered_angles": covered,
            "uncovered_angles": len(grid) - covered,
            "high_priority_blind_spots": blind,
        }
