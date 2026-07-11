"""Historical feature panel v0 (Step 74): no-lookahead on a synthetic lake."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from datetime import date, timedelta

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.lake import write_jsonl_rows  # noqa: E402
from trading_lab.features import historical_panel as HP  # noqa: E402

PRICE = ("SPY", "QQQ", "RSP", "HYG", "TLT", "DBC", "SHY")
N = 320  # enough for SMA200 + 63 return


def _dates(n, start="2020-01-02"):
    d0 = date.fromisoformat(start)
    return [(d0 + timedelta(days=i)).isoformat() for i in range(n)]


def _build_lake(tmp):
    dts = _dates(N)
    # price (Tiingo OHLCV: needs 'close')
    for k, sym in enumerate(PRICE):
        rows = [{"instrument_id": f"tiingo:US:{sym}", "date": d, "open": 100 + k + i * 0.1,
                 "high": 101 + k + i * 0.1, "low": 99 + k + i * 0.1, "close": 100 + k + i * 0.1,
                 "volume": 1000, "known_at": f"{d}T22:00:00+00:00"} for i, d in enumerate(dts)]
        write_jsonl_rows(os.path.join(tmp, "tiingo", "ohlcv_daily_raw", f"tiingo_US_{sym}",
                                      f"snap_{sym.lower()}", "part.jsonl"), rows)
    # FRED (value)
    for sid, base in (("DGS10", 4.0), ("DGS2", 3.5), ("SOFR", 5.0)):
        rows = [{"series_id": sid, "date": d, "value": base + i * 0.001, "provider": "fred",
                 "realtime_start": None, "realtime_end": None, "known_at": f"{d}T22:00:00+00:00"}
                for i, d in enumerate(dts)]
        write_jsonl_rows(os.path.join(tmp, "macro", "fred", sid, f"snap_{sid.lower()}", "part.jsonl"), rows)
    # CBOE vol
    for sid, base in (("VIX", 15.0), ("VIX3M", 16.0)):
        rows = [{"series_id": sid, "date": d, "value": base + (i % 5), "provider": "cboe",
                 "known_at": f"{d}T22:00:00+00:00"} for i, d in enumerate(dts)]
        write_jsonl_rows(os.path.join(tmp, "vol", "cboe", sid, f"snap_{sid.lower()}", "part.jsonl"), rows)
    # ALFRED vintages (value + realtime_start = date)
    for sid, base in (("WALCL", 7000000.0), ("RRPONTSYD", 2.0), ("WTREGEN", 800000.0),
                      ("NFCI", -0.5), ("T5YIE", 2.3), ("BAMLH0A0HYM2", 3.0), ("BAMLC0A0CM", 1.0)):
        rows = [{"series_id": sid, "date": d, "value": base + i * 0.01, "provider": "alfred",
                 "realtime_start": d, "realtime_end": "9999-12-31", "known_at": f"{d}T00:00:00+00:00"}
                for i, d in enumerate(dts)]
        write_jsonl_rows(os.path.join(tmp, "macro", "alfred", sid, f"snap_{sid.lower()}", "part.jsonl"), rows)


class TestHistoricalPanel(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = self._tmp.name
        _build_lake(self.lake)
        self.panel = HP.build_historical_panel(self.lake, start="2020-01-02", end="2020-11-15")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_panel_has_dates_and_features(self) -> None:
        self.assertGreater(self.panel["n_dates"], 100)
        self.assertEqual(self.panel["lookahead_fail"], 0)
        self.assertFalse(self.panel["is_trade_signal"])

    def test_early_dates_have_fewer_features(self) -> None:
        # before 63/200-bar history, returns/SMA are absent
        first = self.panel["rows"][0]["features"]
        self.assertNotIn("spy_return_63d", first)   # needs 64 bars
        self.assertNotIn("spy_price_above_sma200", first)  # needs 201 bars

    def test_later_dates_have_full_features(self) -> None:
        last = self.panel["rows"][-1]["features"]
        for fid in ("spy_return_63d", "spy_price_above_sma200", "yield_curve_10y_2y",
                    "vix_level", "vix_term_structure_slope", "net_liquidity_change_4w",
                    "hy_oas_level", "breakeven_5y_change_63d"):
            self.assertIn(fid, last)

    def test_no_lookahead_value_matches_manual(self) -> None:
        # dgs10 at a mid date: value known = bar dated (t-1) since lag=1
        row = next(r for r in self.panel["rows"] if r["date"] == "2020-06-01")
        # DGS10 base 4.0 + i*0.001 ; date index for 2020-05-31 (t-1)
        from datetime import date as D
        idx = (D(2020, 5, 31) - D(2020, 1, 2)).days
        self.assertAlmostEqual(row["features"]["dgs10_level"], 4.0 + idx * 0.001, places=6)

    def test_coverage_reported(self) -> None:
        self.assertIn("dgs10_level", self.panel["coverage"])
        self.assertGreater(self.panel["coverage"]["dgs10_level"], 0)

    def test_artifact_written(self) -> None:
        out = os.path.join(self.lake, "features", "hist", "panel.jsonl")
        p = HP.build_historical_panel(self.lake, output_path=out, start="2020-01-02", end="2020-06-01")
        self.assertTrue(os.path.exists(out))
        self.assertEqual(p["feature_artifact_path"], out)

    def test_known_at_mode_strict_by_default(self) -> None:
        self.assertEqual(self.panel["known_at_mode"], "strict_market_calendar")


class TestStrictKnownAt(unittest.TestCase):
    """Step 111: strict next-session availability, no same-day leakage."""

    def _series(self):
        # real trading days Mon..Fri then next Mon, values 1..6
        dts = ["2024-06-10", "2024-06-11", "2024-06-12", "2024-06-13", "2024-06-14", "2024-06-17"]
        rows = [{"date": d, "value": float(i + 1)} for i, d in enumerate(dts)]
        return HP.NonVintageSeries("tiingo", "SPY", rows, strict=True)

    def test_no_same_day_close(self) -> None:
        s = self._series()
        # Friday's own close is NOT visible on Friday -> sees Thursday (value 4)
        self.assertEqual(s.value_asof(date(2024, 6, 14)), 4.0)

    def test_friday_close_visible_next_monday(self) -> None:
        s = self._series()
        # Friday close (value 5) becomes visible the next session (Monday 06-17)
        self.assertEqual(s.value_asof(date(2024, 6, 17)), 5.0)

    def test_weekend_not_a_new_known_at(self) -> None:
        s = self._series()
        # Saturday/Sunday add nothing knowable beyond Friday's prior-session state
        self.assertEqual(s.value_asof(date(2024, 6, 15)), 4.0)  # Sat: still Thursday
        self.assertEqual(s.value_asof(date(2024, 6, 16)), 4.0)  # Sun: still Thursday


if __name__ == "__main__":
    unittest.main()
