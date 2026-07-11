"""Backtest readiness framework (Steps 121-128). NO returns/PnL/Sharpe anywhere."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.research.backtest import h09_spec, splits  # noqa: E402
from trading_lab.research.backtest.cost_model import CostModelV0  # noqa: E402
from trading_lab.research.backtest.exposure import STANCE_ACTIVE, exposure_for_day  # noqa: E402
from trading_lab.research.backtest.harness import BacktestHarness  # noqa: E402
from trading_lab.research.backtest.preflight import PASS, WARN, preflight_audit  # noqa: E402


class TestCostModel(unittest.TestCase):
    def test_cost_scales_with_turnover(self) -> None:
        c = CostModelV0()
        self.assertEqual(c.cost_bps(0.0), 0.0)
        self.assertAlmostEqual(c.cost_bps(1.0), c.fee_bps + c.slippage_bps)
        self.assertGreater(c.cost_bps(1.0, stressed=True), c.cost_bps(1.0))

    def test_negative_turnover_raises(self) -> None:
        with self.assertRaises(ValueError):
            CostModelV0().cost_bps(-0.1)

    def test_not_optimised(self) -> None:
        self.assertFalse(CostModelV0().describe()["optimised"])


class TestSplits(unittest.TestCase):
    def test_assignment(self) -> None:
        self.assertEqual(splits.split_for_date("2020-06-01"), "train_design")
        self.assertEqual(splits.split_for_date("2024-03-01"), "validation")
        self.assertEqual(splits.split_for_date("2025-06-01"), "oos_holdout")
        self.assertTrue(splits.is_oos("2026-01-02"))

    def test_oos_reserved_recent(self) -> None:
        a, b = splits.split_bounds("oos_holdout")
        self.assertEqual(a, "2025-01-01")


class TestH09Spec(unittest.TestCase):
    def _crowd(self):
        return {"tech_vs_market_63d": 0.10, "sector_breadth_positive_63d": 0.4,
                "sector_dispersion_63d": 0.05}

    def test_active_when_narrow_tech_weak_breadth(self) -> None:
        self.assertTrue(h09_spec.h09_active(self._crowd(), "growth_risk_on"))

    def test_excluded_regimes_block(self) -> None:
        self.assertFalse(h09_spec.h09_active(self._crowd(), "volatility_shock"))
        self.assertFalse(h09_spec.h09_active(self._crowd(), "recession"))

    def test_broad_breadth_not_active(self) -> None:
        fm = dict(self._crowd(), sector_breadth_positive_63d=0.8)
        self.assertFalse(h09_spec.h09_active(fm, "growth_risk_on"))

    def test_exposure_is_not_a_trade(self) -> None:
        ex = exposure_for_day("2025-06-02", self._crowd(), "growth_risk_on")
        self.assertTrue(ex.is_active)
        self.assertEqual(ex.stance, STANCE_ACTIVE)
        self.assertFalse(ex.is_trade_signal)
        self.assertFalse(ex.is_allocation)


def _panel():
    rows, tl = [], []
    plan = [("2021-06-01", 30), ("2024-03-01", 20), ("2025-06-02", 20)]  # one date per split + count
    # build N consecutive-ish dates per split with ~half active
    samples = {
        "train_design": ["2021-06-%02d" % d for d in range(1, 21)],
        "validation": ["2024-03-%02d" % d for d in range(1, 21)],
        "oos_holdout": ["2025-06-%02d" % d for d in range(1, 21)],
    }
    for sp, dates in samples.items():
        for i, d in enumerate(dates):
            active = i % 2 == 0  # half active
            fm = {"tech_vs_market_63d": 0.10 if active else 0.0,
                  "sector_breadth_positive_63d": 0.4 if active else 0.7,
                  "sector_dispersion_63d": 0.05}
            rows.append({"date": d, "features": fm})
            tl.append({"date": d, "primary_regime": "growth_risk_on"})
    return rows, tl


class TestHarnessDryRun(unittest.TestCase):
    def setUp(self) -> None:
        rows, tl = _panel()
        self.h = BacktestHarness(
            panel_summary={"known_at_mode": "strict_market_calendar", "lookahead_fail": 0},
            panel_rows=rows, timeline=tl, cost_model=CostModelV0())
        self.dry = self.h.dry_run()

    def test_no_returns_computed(self) -> None:
        self.assertFalse(self.dry["returns_computed"])
        self.assertFalse(self.dry["uses_pnl"])

    def test_harness_has_no_return_method(self) -> None:
        for forbidden in ("compute_returns", "pnl", "sharpe", "run_backtest"):
            self.assertFalse(hasattr(self.h, forbidden))

    def test_split_counts(self) -> None:
        self.assertEqual(self.dry["per_split"]["oos_holdout"]["n_dates"], 20)
        self.assertGreaterEqual(self.dry["per_split"]["oos_holdout"]["n_h09_active"], 10)

    def test_features_present(self) -> None:
        self.assertTrue(self.dry["all_h09_features_present"])

    def test_preflight_pass_or_warn(self) -> None:
        pf = preflight_audit(self.dry)
        self.assertIn(pf["verdict"], (PASS, WARN))
        self.assertTrue(pf["go_allowed"])
        self.assertEqual(pf["checks"]["pit_strict"]["status"], PASS)

    def test_preflight_fails_without_pit(self) -> None:
        self.dry["known_at_mode"] = "d1_calendar_mvp"
        pf = preflight_audit(self.dry)
        self.assertEqual(pf["verdict"], "FAIL")
        self.assertFalse(pf["go_allowed"])


if __name__ == "__main__":
    unittest.main()
