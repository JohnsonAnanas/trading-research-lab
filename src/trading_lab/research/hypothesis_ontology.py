"""Edge-hypothesis ontology (Step 101).

A taxonomy + record for **falsifiable edge hypotheses** — NOT strategies. A
hypothesis is a testable claim about market mechanics; it may only become a
strategy after surviving conceptual, data and PIT refutation (Steps 104-109) and,
later, an honest out-of-sample test. **No forward returns, no PnL, no signal here.**
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

#: The 8 hypothesis categories the lab works in.
CATEGORIES: Tuple[str, ...] = (
    "regime_transition",
    "regime_persistence",
    "cross_asset_confirmation",
    "breadth_rotation",
    "credit_stress_proxy",
    "volatility_compression_expansion",
    "reflation_sequence",
    "crowding_bubble_precursor",
)

#: How a hypothesis depends on point-in-time correctness.
PIT_DEPENDENCY = ("pit", "labelled_non_pit_proxy", "none")


@dataclass
class EdgeHypothesis:
    """A single falsifiable hypothesis (descriptive, never a trade rule)."""

    hyp_id: str
    category: str
    thesis: str                       # one-line edge thesis it belongs to
    statement: str                    # the falsifiable claim
    mechanism: str                    # WHY it could be true (economics)
    required_datasets: List[str] = field(default_factory=list)
    feature_dependencies: List[str] = field(default_factory=list)
    falsification_conditions: List[str] = field(default_factory=list)
    false_positive_risk: str = ""
    expected_horizon: str = ""        # e.g. "days", "weeks", "1-3 months"
    why_not_beta: str = ""            # why it is not just market/vol/regime beta
    screen_regimes: List[str] = field(default_factory=list)  # regimes it references
    paid_data: bool = False           # requires data we do not have (e.g. options)
    pit_dependency: str = "pit"

    def validate(self) -> None:
        if self.category not in CATEGORIES:
            raise ValueError(f"{self.hyp_id}: unknown category {self.category!r}")
        if self.pit_dependency not in PIT_DEPENDENCY:
            raise ValueError(f"{self.hyp_id}: bad pit_dependency {self.pit_dependency!r}")
        for fld in ("statement", "mechanism", "why_not_beta"):
            if not getattr(self, fld):
                raise ValueError(f"{self.hyp_id}: missing {fld}")
        if not self.falsification_conditions:
            raise ValueError(f"{self.hyp_id}: a hypothesis MUST be falsifiable")

    def to_dict(self) -> dict:
        return dict(self.__dict__)
