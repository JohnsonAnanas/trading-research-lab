"""early_cycle_reflation regime (Step 95): fires on its scenario, distinct from neighbours."""
from __future__ import annotations

import os
import sys
import unittest
from types import SimpleNamespace

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.validation.regime_monitor import MarketRegimeMonitor  # noqa: E402
from trading_lab.validation.regime_scenarios import scenario_feature_values  # noqa: E402

ASOF = "2026-01-15"


def _fm(name, **ov):
    fm = {v.feature_id: v.value for v in scenario_feature_values(name, ASOF)}
    fm.update(ov)
    return [SimpleNamespace(feature_id=k, value=v) for k, v in fm.items()]


class TestReflation(unittest.TestCase):
    def setUp(self) -> None:
        self.monitor = MarketRegimeMonitor()

    def test_reflation_scenario(self) -> None:
        c = self.monitor.classify(_fm("early_cycle_reflation"), ASOF)
        self.assertEqual(c.primary_regime, "early_cycle_reflation")
        self.assertGreaterEqual(c.confidence, 0.6)
        self.assertFalse(c.is_trade_signal)

    def test_distinct_from_growth(self) -> None:
        # growth scenario (tech leadership, tight credit) must NOT become reflation
        c = self.monitor.classify(_fm("growth_risk_on"), ASOF)
        self.assertEqual(c.primary_regime, "growth_risk_on")

    def test_distinct_from_inflation(self) -> None:
        c = self.monitor.classify(_fm("inflation_commodity"), ASOF)
        self.assertEqual(c.primary_regime, "inflation_commodity")

    def test_distinct_from_broadening(self) -> None:
        c = self.monitor.classify(_fm("broadening_cyclical"), ASOF)
        self.assertEqual(c.primary_regime, "broadening_cyclical")

    def test_credit_proxy_required_not_oas(self) -> None:
        # reflation should still fire with NO OAS present (uses hyg_drawdown proxy)
        c = self.monitor.classify(_fm("early_cycle_reflation", hy_oas_level=None,
                                       hy_oas_change_20d=None, ig_oas_change_20d=None), ASOF)
        self.assertEqual(c.primary_regime, "early_cycle_reflation")

    def test_high_rate_base_blocks_reflation(self) -> None:
        # rates NOT from a low base (DGS10 high) -> not early-cycle
        c = self.monitor.classify(_fm("early_cycle_reflation", dgs10_level=4.8), ASOF)
        self.assertNotEqual(c.primary_regime, "early_cycle_reflation")


if __name__ == "__main__":
    unittest.main()
