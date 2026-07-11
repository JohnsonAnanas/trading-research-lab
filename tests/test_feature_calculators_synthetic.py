"""Feature calculators on synthetic series (Step 50): PIT, no-lookahead, errors."""
from __future__ import annotations

import math
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features import calculators as C  # noqa: E402
from trading_lab.features.time_series import (  # noqa: E402
    TimeSeriesError,
    asof_points,
    make_synthetic_series,
    assert_known_at_available,
)

ASOF = "2026-03-01"


def _linear_series(n=120, start="2025-11-01", step=1.0, base=100.0):
    return make_synthetic_series("synthetic:LIN", start, [base + i * step for i in range(n)])


class TestCalculators(unittest.TestCase):
    def setUp(self) -> None:
        self.s = _linear_series()

    def test_simple_return_known_value(self) -> None:
        # values: base + i; last index 119 -> 219, lookback 10 -> index 109 -> 209
        r = C.simple_return(self.s, ASOF, 10)
        self.assertAlmostEqual(r, 219.0 / 209.0 - 1.0, places=9)

    def test_log_return_known_value(self) -> None:
        r = C.log_return(self.s, ASOF, 10)
        self.assertAlmostEqual(r, math.log(219.0 / 209.0), places=9)

    def test_change_over_window(self) -> None:
        self.assertAlmostEqual(C.change_over_window(self.s, ASOF, 10), 10.0, places=9)

    def test_sma_excludes_current_bar(self) -> None:
        # window of 5 before the current bar = values 214..218 -> mean 216
        self.assertAlmostEqual(C.simple_moving_average(self.s, ASOF, 5), 216.0, places=9)

    def test_price_above_sma_true_for_uptrend(self) -> None:
        self.assertTrue(C.price_above_sma(self.s, ASOF, 20))

    def test_price_above_sma_false_for_downtrend(self) -> None:
        down = make_synthetic_series("synthetic:DOWN", "2025-11-01", [300.0 - i for i in range(120)])
        self.assertFalse(C.price_above_sma(down, ASOF, 20))

    def test_spread_and_ratio(self) -> None:
        a = make_synthetic_series("a", "2026-02-20", [10.0, 11.0, 12.0])
        b = make_synthetic_series("b", "2026-02-20", [4.0, 5.0, 6.0])
        self.assertAlmostEqual(C.spread(a, b, "2026-02-22"), 6.0, places=9)
        self.assertAlmostEqual(C.ratio(a, b, "2026-02-22"), 2.0, places=9)

    def test_zscore_excludes_current_bar(self) -> None:
        # window with variation, then a jump -> positive z-score
        s = make_synthetic_series("z", "2026-02-01", [10.0, 11.0] * 5 + [20.0])
        z = C.zscore(s, "2026-02-11", 10)
        self.assertGreater(z, 0.0)

    def test_realized_volatility_positive(self) -> None:
        s = make_synthetic_series("v", "2026-01-01", [100.0 * (1.01 ** i) for i in range(40)])
        rv = C.realized_volatility(s, "2026-02-20", 20)
        self.assertGreaterEqual(rv, 0.0)

    def test_deterministic(self) -> None:
        self.assertEqual(C.simple_return(self.s, ASOF, 30), C.simple_return(self.s, ASOF, 30))

    def test_asof_excludes_future_known_at(self) -> None:
        # only points dated on/before asof are visible
        s = make_synthetic_series("f", "2026-02-25", [1.0, 2.0, 3.0, 4.0, 5.0])
        visible = asof_points(s, "2026-02-27")
        self.assertEqual(len(visible), 3)  # 25, 26, 27
        self.assertEqual(visible[-1].value, 3.0)

    def test_assert_known_at_available_flags_future(self) -> None:
        s = make_synthetic_series("g", "2026-02-25", [1.0, 2.0, 3.0])
        with self.assertRaises(TimeSeriesError):
            assert_known_at_available(s.points, "2026-02-26")  # 3rd point is future

    def test_calculator_only_sees_visible_history(self) -> None:
        s = make_synthetic_series("h", "2026-02-25", [1.0, 2.0, 3.0, 4.0, 5.0])
        # at asof 2026-02-27 only 3 points visible -> lookback 4 impossible
        with self.assertRaises(C.InsufficientHistoryError):
            C.simple_return(s, "2026-02-27", 4)

    def test_describe_calculator_policies(self) -> None:
        self.assertTrue(C.describe_calculator("simple_moving_average")["should_exclude_current_bar"])
        self.assertFalse(C.describe_calculator("simple_return")["should_exclude_current_bar"])
        with self.assertRaises(C.CalculatorError):
            C.describe_calculator("nope")


# Per-calculator insufficient-history coverage.
_WINDOW_CALCS = [
    ("simple_return", lambda s: C.simple_return(s, "2026-02-12", 30)),
    ("log_return", lambda s: C.log_return(s, "2026-02-12", 30)),
    ("change_over_window", lambda s: C.change_over_window(s, "2026-02-12", 30)),
    ("simple_moving_average", lambda s: C.simple_moving_average(s, "2026-02-12", 30)),
    ("price_above_sma", lambda s: C.price_above_sma(s, "2026-02-12", 30)),
    ("zscore", lambda s: C.zscore(s, "2026-02-12", 30)),
    ("realized_volatility", lambda s: C.realized_volatility(s, "2026-02-12", 30)),
]


def _make_insufficient_test(fn):
    def t(self):
        short = make_synthetic_series("short", "2026-02-10", [1.0, 2.0, 3.0])
        with self.assertRaises(C.InsufficientHistoryError):
            fn(short)
    return t


for _name, _fn in _WINDOW_CALCS:
    setattr(TestCalculators, f"test_insufficient_{_name}", _make_insufficient_test(_fn))


if __name__ == "__main__":
    unittest.main()
