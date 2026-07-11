"""Cross-asset feature units (Step 61) on synthetic series. No network, no data."""
from __future__ import annotations

import math
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.calculators import InsufficientHistoryError  # noqa: E402
from trading_lab.features.cross_asset import (  # noqa: E402
    CrossAssetError,
    compute_relative_feature,
    compute_symbol_return_features,
)
from trading_lab.features.time_series import make_synthetic_series  # noqa: E402


def _series(symbol, values, start="2025-01-01"):
    return make_synthetic_series(
        f"tiingo:US:{symbol}:close", start, values,
        source_snapshot_id=f"snap_{symbol.lower()}",
    )


def _two_symbol_returns():
    spy = _series("SPY", [100.0 + i for i in range(120)])
    qqq = _series("QQQ", [200.0 + 2 * i for i in range(120)])
    asof = spy.points[-1].date
    return compute_symbol_return_features({"SPY": spy, "QQQ": qqq}, asof), asof


class TestCrossAssetUnits(unittest.TestCase):
    def test_returns_deterministic(self) -> None:
        returns, _ = _two_symbol_returns()
        self.assertAlmostEqual(returns["SPY"]["return"], math.log((100.0 + 119) / (100.0 + 56)), places=10)
        self.assertEqual(returns["SPY"]["ref_point"].source_snapshot_id, "snap_spy")

    def test_relative_is_left_minus_right(self) -> None:
        returns, asof = _two_symbol_returns()
        fv = compute_relative_feature("qqq_spy_relative_63d", "QQQ", "SPY", returns, "leadership", asof)
        expected = round(returns["QQQ"]["return"] - returns["SPY"]["return"], 8)
        self.assertEqual(fv.value, expected)
        self.assertEqual(fv.feature_id, "qqq_spy_relative_63d")

    def test_missing_symbol_raises(self) -> None:
        returns, asof = _two_symbol_returns()
        with self.assertRaises(CrossAssetError):
            compute_relative_feature("hyg_tlt_relative_63d", "HYG", "TLT", returns, "risk_appetite", asof)

    def test_source_snapshot_ids_preserved(self) -> None:
        returns, asof = _two_symbol_returns()
        fv = compute_relative_feature("qqq_spy_relative_63d", "QQQ", "SPY", returns, "leadership", asof)
        self.assertEqual(fv.metadata["source_snapshot_ids"], ["snap_qqq", "snap_spy"])
        self.assertEqual(fv.source_snapshot_id, "snap_qqq+snap_spy")

    def test_not_trade_signal_no_regime(self) -> None:
        returns, asof = _two_symbol_returns()
        fv = compute_relative_feature("qqq_spy_relative_63d", "QQQ", "SPY", returns, "leadership", asof)
        self.assertFalse(fv.metadata["is_trade_signal"])
        self.assertFalse(fv.metadata["uses_regime_classification"])

    def test_metadata_caveats_present(self) -> None:
        returns, asof = _two_symbol_returns()
        fv = compute_relative_feature("rsp_spy_relative_63d", "QQQ", "SPY", returns, "breadth", asof)
        for key in ("known_at_policy", "point_in_time_caveat", "source_is_non_pit_mvp", "family"):
            self.assertIn(key, fv.metadata)
        self.assertEqual(fv.metadata["known_at_policy"], "fetch_time_as_known_at_mvp_non_pit")

    def test_insufficient_history_raises(self) -> None:
        short = {"SPY": _series("SPY", [100.0 + i for i in range(20)])}
        with self.assertRaises(InsufficientHistoryError):
            compute_symbol_return_features(short, short["SPY"].points[-1].date)


if __name__ == "__main__":
    unittest.main()
