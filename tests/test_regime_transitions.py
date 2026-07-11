"""Transition-risk detection on synthetic scenarios (Step 49)."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.validation.regime_monitor import MarketRegimeMonitor  # noqa: E402
from trading_lab.validation.regime_scenarios import (  # noqa: E402
    all_scenarios,
    scenario_feature_values,
)

ASOF = "2026-01-15"


def _fm(name):
    return {v.feature_id: v.value for v in scenario_feature_values(name, ASOF)}


class TestRegimeTransitions(unittest.TestCase):
    def setUp(self) -> None:
        self.monitor = MarketRegimeMonitor()

    def test_empty_map_zero_risk(self) -> None:
        self.assertEqual(self.monitor.detect_transition_risk({}), 0.0)

    def test_growth_is_calm(self) -> None:
        self.assertEqual(self.monitor.detect_transition_risk(_fm("growth_risk_on")), 0.0)

    def test_volatility_shock_high_risk(self) -> None:
        self.assertGreater(
            self.monitor.detect_transition_risk(_fm("volatility_shock")), 0.3
        )

    def test_stress_exceeds_calm(self) -> None:
        calm = self.monitor.detect_transition_risk(_fm("growth_risk_on"))
        for stressed in ("credit_stress", "volatility_shock", "recession", "deleveraging"):
            self.assertGreater(
                self.monitor.detect_transition_risk(_fm(stressed)), calm, msg=stressed
            )

    def test_adding_precursor_raises_risk(self) -> None:
        base = {"vix_level": 18.0}
        self.assertEqual(self.monitor.detect_transition_risk(base), 0.0)
        worse = dict(base, hy_oas_change_20d=120.0, vix_change_20d=10.0)
        self.assertGreater(self.monitor.detect_transition_risk(worse), 0.0)

    def test_risk_in_unit_interval(self) -> None:
        for name in all_scenarios():
            r = self.monitor.detect_transition_risk(_fm(name))
            self.assertGreaterEqual(r, 0.0)
            self.assertLessEqual(r, 1.0)


def _make_risk_bounds_test(name):
    def t(self):
        c = self.monitor.classify(scenario_feature_values(name, ASOF), ASOF)
        self.assertGreaterEqual(c.transition_risk, 0.0)
        self.assertLessEqual(c.transition_risk, 1.0)
    return t


for _name in all_scenarios():
    setattr(TestRegimeTransitions, f"test_classification_risk_{_name}",
            _make_risk_bounds_test(_name))


if __name__ == "__main__":
    unittest.main()
