"""H09 OOS forward-measurement module (Step 131.B). Strictly forward, no same-day."""
from __future__ import annotations

import math
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.research.backtest.oos_test import conditional_forward_stats, forward_log_return  # noqa: E402

DATES = [f"2025-01-{i:02d}" for i in range(1, 21)]  # 20 sequential dates
VALUES = [100.0 * (1.01 ** i) for i in range(20)]   # +1%/step


class TestForward(unittest.TestCase):
    def test_strictly_forward(self) -> None:
        # decision on date[5]; entry = date[6] (strictly after), horizon 3 -> exit date[9]
        r = forward_log_return(DATES, VALUES, DATES[5], 3)
        self.assertAlmostEqual(r, math.log(VALUES[9] / VALUES[6]), places=9)

    def test_no_future_data_returns_none(self) -> None:
        self.assertIsNone(forward_log_return(DATES, VALUES, DATES[-1], 3))
        self.assertIsNone(forward_log_return(DATES, VALUES, DATES[18], 5))

    def test_decision_date_not_used_as_entry(self) -> None:
        # entry must be > decision_date (no same-day execution)
        r_dec = forward_log_return(DATES, VALUES, DATES[4], 2)
        # equivalent: ln(values[7]/values[5]) (entry index 5 = date[5] > date[4])
        self.assertAlmostEqual(r_dec, math.log(VALUES[7] / VALUES[5]), places=9)


class TestConditional(unittest.TestCase):
    def test_conditional_vs_unconditional(self) -> None:
        active = [DATES[2], DATES[4]]
        res = conditional_forward_stats(active, DATES, DATES, VALUES, horizon=2, roundtrip_cost=0.0008)
        self.assertEqual(res["active_net"]["n"], 2)
        self.assertGreater(res["unconditional"]["n"], 2)
        self.assertIsNotNone(res["excess_active_minus_uncond"])
        self.assertIsNotNone(res["hit_rate_below_uncond_median"])

    def test_cost_reduces_active_return(self) -> None:
        active = [DATES[2]]
        no_cost = conditional_forward_stats(active, DATES, DATES, VALUES, 2, 0.0)
        with_cost = conditional_forward_stats(active, DATES, DATES, VALUES, 2, 0.01)
        self.assertGreater(no_cost["active_net"]["mean"], with_cost["active_net"]["mean"])


if __name__ == "__main__":
    unittest.main()
