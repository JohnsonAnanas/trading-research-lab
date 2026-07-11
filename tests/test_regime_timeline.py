"""Regime timeline + diagnostics (Steps 75-77) on synthetic panel rows. Read-only."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.validation.regime_diagnostics import event_window_check, regime_rule_health  # noqa: E402
from trading_lab.validation.regime_scenarios import scenario_feature_values  # noqa: E402
from trading_lab.validation.regime_states import ALL_REGIMES  # noqa: E402
from trading_lab.validation.regime_timeline import (  # noqa: E402
    build_regime_timeline,
    regime_changes,
    regime_distribution,
    transition_matrix,
)


def _row(date, scenario):
    fmap = {v.feature_id: v.value for v in scenario_feature_values(scenario, date)}
    return {"date": date, "features": fmap, "n_features": len(fmap)}


def _panel():
    rows = []
    # growth in 2023-2024 window, credit_stress in 2023-03 (banking), volatility in covid window
    for d in ("2023-07-03", "2023-07-04", "2024-01-02", "2024-06-03"):
        rows.append(_row(d, "growth_risk_on"))
    for d in ("2023-03-10", "2023-03-13"):
        rows.append(_row(d, "credit_stress"))
    for d in ("2020-03-02", "2020-03-09"):
        rows.append(_row(d, "volatility_shock"))
    for d in ("2025-02-03", "2025-02-04"):
        rows.append(_row(d, "sideways_choppy"))
    return sorted(rows, key=lambda r: r["date"])


class TestTimeline(unittest.TestCase):
    def setUp(self) -> None:
        self.panel = _panel()
        self.timeline = build_regime_timeline(self.panel)

    def test_classifies_each_date(self) -> None:
        self.assertEqual(len(self.timeline), len(self.panel))
        by_date = {t["date"]: t for t in self.timeline}
        self.assertEqual(by_date["2023-07-03"]["primary_regime"], "growth_risk_on")
        self.assertEqual(by_date["2023-03-10"]["primary_regime"], "credit_stress")
        self.assertEqual(by_date["2020-03-02"]["primary_regime"], "volatility_shock")

    def test_no_trade_signal_field(self) -> None:
        self.assertTrue(all(not t["is_trade_signal"] for t in self.timeline))

    def test_distribution_sums(self) -> None:
        dist = regime_distribution(self.timeline)
        self.assertEqual(sum(d["days"] for d in dist.values()), len(self.timeline))
        self.assertEqual(dist["growth_risk_on"]["days"], 4)

    def test_transition_matrix(self) -> None:
        mat = transition_matrix(self.timeline)
        self.assertEqual(set(mat), set(ALL_REGIMES))
        total = sum(v for row in mat.values() for v in row.values())
        self.assertEqual(total, len(self.timeline) - 1)

    def test_regime_changes(self) -> None:
        self.assertGreaterEqual(regime_changes(self.timeline), 1)


class TestDiagnostics(unittest.TestCase):
    def setUp(self) -> None:
        self.timeline = build_regime_timeline(_panel())

    def test_event_windows(self) -> None:
        evs = {e["name"]: e for e in event_window_check(self.timeline)}
        # banking_stress_2023 window should see credit_stress -> plausible
        self.assertEqual(evs["banking_stress_2023"]["status"], "plausible")
        # ai_growth window sees growth -> plausible
        self.assertEqual(evs["ai_growth_leadership_2023_2024"]["status"], "plausible")
        # covid window sees volatility_shock -> plausible
        self.assertEqual(evs["covid_crash_2020"]["status"], "plausible")

    def test_rule_health(self) -> None:
        health = regime_rule_health(self.timeline, list(ALL_REGIMES))
        self.assertEqual(health["n_days"], len(self.timeline))
        self.assertIn("flags", health)
        self.assertIn("regime_changes", health)
        # many regimes never triggered in this tiny panel -> flagged
        self.assertTrue(any("never_triggered" in f for f in health["flags"]))


if __name__ == "__main__":
    unittest.main()
