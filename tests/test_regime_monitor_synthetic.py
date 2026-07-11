"""Market Regime Monitor v0 on synthetic scenarios (Step 49).

Every scenario classifies to its expected regime; every classification is NOT a
trading signal. No real data, no network.
"""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.validation.regime_monitor import (  # noqa: E402
    MIN_REQUIRED_PRESENT,
    MarketRegimeMonitor,
)
from trading_lab.validation.regime_scenarios import (  # noqa: E402
    all_scenarios,
    expected_regime,
    scenario_feature_values,
)
from trading_lab.validation.regime_states import ACTIVE_REGIMES, UNKNOWN  # noqa: E402

ASOF = "2026-01-15"


class TestRegimeMonitorSynthetic(unittest.TestCase):
    def setUp(self) -> None:
        self.monitor = MarketRegimeMonitor()

    def test_required_features_listed(self) -> None:
        req = self.monitor.required_features()
        self.assertGreaterEqual(len(req), 20)
        self.assertIn("hy_oas_change_20d", req)

    def test_score_regimes_returns_all_active(self) -> None:
        fm = {v.feature_id: v.value for v in scenario_feature_values("growth_risk_on", ASOF)}
        scores = self.monitor.score_regimes(fm)
        self.assertEqual(set(scores), set(ACTIVE_REGIMES))

    def test_unknown_scenario_abstains(self) -> None:
        vals = scenario_feature_values("unknown_missing_features", ASOF)
        c = self.monitor.classify(vals, ASOF)
        self.assertEqual(c.primary_regime, UNKNOWN)
        self.assertTrue(c.missing_features)
        self.assertFalse(c.is_trade_signal)

    def test_sideways_is_fallback_for_directionless(self) -> None:
        c = self.monitor.classify(scenario_feature_values("sideways_choppy", ASOF), ASOF)
        self.assertEqual(c.primary_regime, "sideways_choppy")
        self.assertFalse(c.secondary_regimes)

    def test_too_few_features_is_unknown(self) -> None:
        vals = scenario_feature_values("growth_risk_on", ASOF)[:MIN_REQUIRED_PRESENT - 1]
        c = self.monitor.classify(vals, ASOF)
        self.assertEqual(c.primary_regime, UNKNOWN)

    def test_active_scenarios_have_high_confidence(self) -> None:
        for name in all_scenarios():
            if name in ("unknown_missing_features", "sideways_choppy"):
                continue
            c = self.monitor.classify(scenario_feature_values(name, ASOF), ASOF)
            self.assertGreaterEqual(c.confidence, 0.6, msg=f"{name} conf {c.confidence}")


def _make_classify_test(name, expected):
    def t(self):
        c = self.monitor.classify(scenario_feature_values(name, ASOF), ASOF)
        self.assertEqual(
            c.primary_regime, expected,
            msg=f"{name}: got {c.primary_regime} (evidence={c.evidence})",
        )
    return t


def _make_no_signal_test(name):
    def t(self):
        c = self.monitor.classify(scenario_feature_values(name, ASOF), ASOF)
        self.assertFalse(c.is_trade_signal)
    return t


for _name in all_scenarios():
    setattr(TestRegimeMonitorSynthetic, f"test_classify_{_name}",
            _make_classify_test(_name, expected_regime(_name)))
    setattr(TestRegimeMonitorSynthetic, f"test_no_trade_signal_{_name}",
            _make_no_signal_test(_name))


if __name__ == "__main__":
    unittest.main()
