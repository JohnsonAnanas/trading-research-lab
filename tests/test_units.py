"""Canonical units + OAS correctness fix (Step 79)."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.units import canonical_unit, to_canonical  # noqa: E402
from trading_lab.validation.regime_monitor import MarketRegimeMonitor  # noqa: E402
from trading_lab.validation.regime_scenarios import scenario_feature_values  # noqa: E402


class TestUnits(unittest.TestCase):
    def test_hy_oas_percent_to_bps(self) -> None:
        self.assertAlmostEqual(to_canonical("hy_oas_level", 2.76), 276.0)  # 2.76% -> 276 bps

    def test_oas_change_pp_to_bps(self) -> None:
        self.assertAlmostEqual(to_canonical("hy_oas_change_20d", 0.75), 75.0)  # +0.75pp -> +75 bps
        self.assertAlmostEqual(to_canonical("ig_oas_change_20d", -0.04), -4.0)

    def test_non_oas_identity(self) -> None:
        self.assertEqual(to_canonical("dgs10_change_20d", 0.14), 0.14)
        self.assertEqual(to_canonical("vix_change_20d", 0.54), 0.54)
        self.assertEqual(to_canonical("net_liquidity_walcl_rrp_tga", 5833720.0), 5833720.0)

    def test_none_and_bool_passthrough(self) -> None:
        self.assertIsNone(to_canonical("hy_oas_level", None))
        self.assertIs(to_canonical("spy_price_above_sma200", True), True)

    def test_canonical_unit_registry(self) -> None:
        self.assertEqual(canonical_unit("hy_oas_level"), "bps")
        self.assertEqual(canonical_unit("net_liquidity_change_4w"), "usd_millions")

    def test_credit_regime_not_structurally_impossible(self) -> None:
        # Feed OAS in PERCENT (as the real ALFRED data is), canonicalize to bps,
        # and confirm credit_stress can now fire (was impossible in v0).
        fm = {v.feature_id: v.value for v in scenario_feature_values("credit_stress", "2026-01-15")}
        # overwrite OAS with realistic PERCENT stress values, then canonicalize
        fm["hy_oas_level"] = 6.0          # 6.0% = 600 bps
        fm["hy_oas_change_20d"] = 1.5     # +1.5pp = +150 bps
        fm["ig_oas_change_20d"] = 0.3     # +0.3pp = +30 bps
        canon = {k: to_canonical(k, v) for k, v in fm.items()}
        from types import SimpleNamespace
        fvs = [SimpleNamespace(feature_id=k, value=v) for k, v in canon.items()]
        c = MarketRegimeMonitor().classify(fvs, "2026-01-15")
        self.assertEqual(c.primary_regime, "credit_stress")
        self.assertFalse(c.is_trade_signal)


if __name__ == "__main__":
    unittest.main()
