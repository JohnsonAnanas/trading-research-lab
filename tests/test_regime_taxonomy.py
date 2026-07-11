"""Regime taxonomy v1 (Step 85): no_clear_signal vs true sideways vs unknown."""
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
from trading_lab.validation.regime_states import NO_CLEAR_SIGNAL, SIDEWAYS_CHOPPY, UNKNOWN  # noqa: E402

ASOF = "2026-01-15"


def _fm_from_scenario(name, **overrides):
    fm = {v.feature_id: v.value for v in scenario_feature_values(name, ASOF)}
    fm.update(overrides)
    return [SimpleNamespace(feature_id=k, value=v) for k, v in fm.items()]


class TestTaxonomyV1(unittest.TestCase):
    def setUp(self) -> None:
        self.monitor = MarketRegimeMonitor()

    def test_true_range_is_sideways(self) -> None:
        # baseline scenario = flat trend, balanced leadership, moderate vol -> true range
        c = self.monitor.classify(_fm_from_scenario("sideways_choppy"), ASOF)
        self.assertEqual(c.primary_regime, SIDEWAYS_CHOPPY)
        self.assertTrue(any("true range" in e for e in c.evidence))

    def test_no_signature_no_range_is_no_clear_signal(self) -> None:
        # strong trend (0.10) breaks the range test, but tight-credit/low-vol growth
        # cannot fire (hy_oas_level 350 > 300) -> nothing matches -> no_clear_signal
        c = self.monitor.classify(_fm_from_scenario("sideways_choppy", spy_return_63d=0.10), ASOF)
        self.assertEqual(c.primary_regime, NO_CLEAR_SIGNAL)
        self.assertNotEqual(c.primary_regime, SIDEWAYS_CHOPPY)
        self.assertFalse(c.is_trade_signal)

    def test_high_dispersion_blocks_sideways(self) -> None:
        c = self.monitor.classify(
            _fm_from_scenario("sideways_choppy", sector_dispersion_63d=0.12), ASOF)
        self.assertEqual(c.primary_regime, NO_CLEAR_SIGNAL)

    def test_low_dispersion_confirms_sideways(self) -> None:
        c = self.monitor.classify(
            _fm_from_scenario("sideways_choppy", sector_dispersion_63d=0.02), ASOF)
        self.assertEqual(c.primary_regime, SIDEWAYS_CHOPPY)
        self.assertTrue(any("dispersion" in e for e in c.evidence))

    def test_too_few_inputs_is_unknown(self) -> None:
        c = self.monitor.classify(_fm_from_scenario("sideways_choppy")[:5], ASOF)
        self.assertEqual(c.primary_regime, UNKNOWN)

    def test_no_clear_signal_lower_confidence_than_sideways(self) -> None:
        sw = self.monitor.classify(_fm_from_scenario("sideways_choppy"), ASOF)
        ncs = self.monitor.classify(_fm_from_scenario("sideways_choppy", spy_return_63d=0.10), ASOF)
        self.assertLess(ncs.confidence, sw.confidence)


if __name__ == "__main__":
    unittest.main()
