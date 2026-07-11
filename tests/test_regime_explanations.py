"""Regime explanations always disclaim trading-signal status (Step 49)."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.validation.regime_monitor import (  # noqa: E402
    NOT_A_TRADING_SIGNAL,
    MarketRegimeMonitor,
)
from trading_lab.validation.regime_scenarios import (  # noqa: E402
    all_scenarios,
    scenario_feature_values,
)

ASOF = "2026-01-15"


class TestRegimeExplanations(unittest.TestCase):
    def setUp(self) -> None:
        self.monitor = MarketRegimeMonitor()

    def test_explain_mentions_not_a_trading_signal(self) -> None:
        c = self.monitor.classify(scenario_feature_values("growth_risk_on", ASOF), ASOF)
        text = self.monitor.explain(c)
        self.assertIn("NOT a trading signal", text)

    def test_explain_mentions_primary_regime(self) -> None:
        c = self.monitor.classify(scenario_feature_values("credit_stress", ASOF), ASOF)
        self.assertIn(c.primary_regime, self.monitor.explain(c))

    def test_explain_disclaims_real_market(self) -> None:
        c = self.monitor.classify(scenario_feature_values("recession", ASOF), ASOF)
        self.assertIn("real current market", self.monitor.explain(c))

    def test_warnings_contain_disclaimer(self) -> None:
        c = self.monitor.classify(scenario_feature_values("growth_risk_on", ASOF), ASOF)
        self.assertIn(NOT_A_TRADING_SIGNAL, c.warnings)


def _make_explain_test(name):
    def t(self):
        c = self.monitor.classify(scenario_feature_values(name, ASOF), ASOF)
        text = self.monitor.explain(c)
        self.assertIn("NOT a trading signal", text)
        self.assertFalse(c.is_trade_signal)
    return t


for _name in all_scenarios():
    setattr(TestRegimeExplanations, f"test_explain_{_name}", _make_explain_test(_name))


if __name__ == "__main__":
    unittest.main()
