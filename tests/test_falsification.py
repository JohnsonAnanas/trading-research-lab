"""Non-PnL falsification of top-5 (Steps 114-118) on synthetic structure. No returns."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.research.falsification_v0 import (  # noqa: E402
    KILL,
    PASS,
    WATCH,
    falsify_h04,
    falsify_h07,
    falsify_h09,
    falsify_h11,
    falsify_h13,
)


def _row(d, **feats):
    return {"date": d, "features": feats}


class TestFalsification(unittest.TestCase):
    def test_h13_pass_when_proxy_deep_and_oas_blind(self) -> None:
        rows = []
        for d in ("2020-03-02", "2020-03-09"):
            rows.append(_row(d, hyg_drawdown=-0.22, vix_level=60.0))   # no hy_oas_level
        for d in ("2022-06-01", "2022-09-01"):
            rows.append(_row(d, hyg_drawdown=-0.19, vix_level=33.0))
        for d in ("2023-03-10", "2023-03-15"):
            rows.append(_row(d, hyg_drawdown=-0.17, vix_level=26.0))
        res = falsify_h13(rows)
        self.assertEqual(res["verdict"], PASS)
        self.assertEqual(res["n_oas_blind"], 3)

    def test_h04_pass_when_real_regime_stickier(self) -> None:
        tl = ([{"date": f"d{i}", "primary_regime": "growth_risk_on"} for i in range(5)]
              + [{"date": "n0", "primary_regime": "no_clear_signal"}]
              + [{"date": f"e{i}", "primary_regime": "growth_risk_on"} for i in range(5)]
              + [{"date": "n1", "primary_regime": "no_clear_signal"}])
        res = falsify_h04(tl)
        self.assertEqual(res["verdict"], PASS)
        self.assertGreater(res["median_run_real"], res["median_run_no_clear"])

    def test_h11_pass_when_dispersion_higher_at_transitions(self) -> None:
        # 2 transition days (high dispersion) + interior days (low dispersion)
        tl = [{"date": "2024-01-01", "primary_regime": "growth_risk_on"},
              {"date": "2024-01-02", "primary_regime": "growth_risk_on"},
              {"date": "2024-01-03", "primary_regime": "inflation_commodity"},  # transition
              {"date": "2024-01-04", "primary_regime": "inflation_commodity"}]
        rows = [_row("2024-01-01", sector_dispersion_63d=0.03),
                _row("2024-01-02", sector_dispersion_63d=0.03),
                _row("2024-01-03", sector_dispersion_63d=0.12),
                _row("2024-01-04", sector_dispersion_63d=0.03)]
        res = falsify_h11(rows, tl)
        self.assertEqual(res["verdict"], PASS)

    def test_h09_distinct_state(self) -> None:
        tl = [{"date": f"d{i}", "primary_regime": r} for i, r in enumerate(
            ["growth_risk_on", "growth_risk_on", "no_clear_signal", "bubble_euphoria"])]
        rows = [_row(f"d{i}", tech_vs_market_63d=0.10, sector_breadth_positive_63d=0.4)
                for i in range(4)]
        res = falsify_h09(rows, tl)
        self.assertIn(res["verdict"], (PASS, WATCH))
        self.assertEqual(res["n_crowding_days"], 4)

    def test_h07_pass_when_confirmation_helps(self) -> None:
        tl = [{"date": "c0", "primary_regime": "inflation_commodity"},
              {"date": "c1", "primary_regime": "inflation_commodity"},
              {"date": "u0", "primary_regime": "no_clear_signal"},
              {"date": "u1", "primary_regime": "broadening_cyclical"}]
        rows = [_row("c0", commodity_return_63d=0.10, energy_commodity_confirmation=1.0),
                _row("c1", commodity_return_63d=0.10, energy_commodity_confirmation=1.0),
                _row("u0", commodity_return_63d=0.10, energy_commodity_confirmation=0.0),
                _row("u1", commodity_return_63d=0.10, energy_commodity_confirmation=0.0)]
        res = falsify_h07(rows, tl)
        self.assertEqual(res["verdict"], PASS)
        self.assertGreater(res["inflation_share_confirmed"], res["inflation_share_unconfirmed"])

    def test_all_return_valid_verdicts(self) -> None:
        # degenerate inputs still produce a verdict (no crash)
        for res in (falsify_h13([]), falsify_h04([]), falsify_h11([], []),
                    falsify_h09([], []), falsify_h07([], [])):
            self.assertIn(res["verdict"], (PASS, WATCH, KILL))


if __name__ == "__main__":
    unittest.main()
