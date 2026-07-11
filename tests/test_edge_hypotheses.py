"""Edge hypothesis ontology / screening / refutation (Steps 101-105, 109). No returns."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.research.hypotheses_v0 import all_hypotheses  # noqa: E402
from trading_lab.research.hypothesis_ontology import CATEGORIES  # noqa: E402
from trading_lab.research.hypothesis_screening import screen_hypotheses  # noqa: E402
from trading_lab.research.refutation import KILL, NEEDS_DATA, RESEARCH_READY, prioritize, top_research_ready  # noqa: E402

HYPS = all_hypotheses()
# everything covered except the paid options feature
AVAILABLE = {f for h in HYPS for f in h.feature_dependencies} - {"skew_25d_spx"}


def _timeline():
    counts = {"growth_risk_on": 40, "inflation_commodity": 36, "no_clear_signal": 110,
              "broadening_cyclical": 27, "recession": 14, "volatility_shock": 9,
              "early_cycle_reflation": 7, "sideways_choppy": 6, "bubble_euphoria": 1}
    tl = []
    for regime, n in counts.items():
        tl += [{"primary_regime": regime} for _ in range(n)]
    return tl


class TestOntology(unittest.TestCase):
    def test_twenty_valid_hypotheses(self) -> None:
        self.assertEqual(len(HYPS), 20)
        for h in HYPS:
            h.validate()  # raises if not falsifiable / missing fields

    def test_all_categories_used(self) -> None:
        used = {h.category for h in HYPS}
        self.assertEqual(used, set(CATEGORIES))

    def test_no_forward_return_fields(self) -> None:
        for h in HYPS:
            blob = (h.statement + h.mechanism + h.why_not_beta).lower()
            self.assertNotIn("sharpe", blob)
            self.assertNotIn("pnl", blob)
            self.assertNotIn("forward return", blob)


class TestScreening(unittest.TestCase):
    def setUp(self) -> None:
        self.screen = screen_hypotheses(HYPS, _timeline(), AVAILABLE)
        self.by = {s["hyp_id"]: s for s in self.screen}

    def test_coverage(self) -> None:
        self.assertEqual(self.by["H01"]["feature_coverage"], 1.0)
        self.assertLess(self.by["H20"]["feature_coverage"], 1.0)  # paid skew missing
        self.assertIn("skew_25d_spx", self.by["H20"]["missing_features"])

    def test_rarity_detected(self) -> None:
        self.assertLess(self.by["H19"]["rarest_regime_pct"], 0.5)  # bubble ~0.5% of days

    def test_no_returns_in_screen(self) -> None:
        for s in self.screen:
            self.assertNotIn("return", " ".join(s.keys()).lower())


class TestPrioritization(unittest.TestCase):
    def setUp(self) -> None:
        self.screen = screen_hypotheses(HYPS, _timeline(), AVAILABLE)
        self.prio = {p["hyp_id"]: p for p in prioritize(HYPS, self.screen)}

    def test_tautology_killed(self) -> None:
        self.assertEqual(self.prio["H14"]["tier"], KILL)  # "near-tautological"

    def test_paid_needs_data(self) -> None:
        self.assertEqual(self.prio["H20"]["tier"], NEEDS_DATA)  # options skew

    def test_short_history_not_research_ready(self) -> None:
        self.assertNotEqual(self.prio["H12"]["tier"], RESEARCH_READY)  # OAS overlap short

    def test_some_research_ready_and_top5(self) -> None:
        rr = [p for p in self.prio.values() if p["tier"] == RESEARCH_READY]
        self.assertGreaterEqual(len(rr), 3)
        top = top_research_ready(list(self.prio.values()), k=5)
        self.assertLessEqual(len(top), 5)
        self.assertTrue(all(p["tier"] == RESEARCH_READY for p in top))


if __name__ == "__main__":
    unittest.main()
