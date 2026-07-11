"""Macro/vol feature computation (Step 68) on a synthetic tempfile lake. No network."""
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
from trading_lab.features import macro_vol as MV  # noqa: E402

EXPECTED_IDS = {
    "dgs10_level", "dgs2_level", "yield_curve_10y_2y", "dgs10_change_20d", "sofr_level",
    "vix_level", "vix_change_20d", "vix_term_structure_slope", "net_liquidity_walcl_rrp_tga",
    "net_liquidity_change_4w", "financial_conditions_nfci", "breakeven_5y",
    "breakeven_5y_change_63d", "hy_oas_level", "hy_oas_change_20d", "ig_oas_change_20d",
}


def _macro_rows(series, gen, n=70, vintage=False, start="2025-01-01"):
    d0 = date.fromisoformat(start)
    out = []
    for i in range(n):
        d = (d0 + timedelta(days=i)).isoformat()
        row = {"series_id": series, "date": d, "value": gen(i),
               "event_time": f"{d}T00:00:00+00:00", "known_at": f"{d}T22:00:00+00:00",
               "provider": "alfred" if vintage else "fred"}
        if vintage:
            row["realtime_start"] = d
            row["realtime_end"] = "9999-12-31"
            row["known_at"] = f"{d}T00:00:00+00:00"
        else:
            row["realtime_start"] = None
            row["realtime_end"] = None
        out.append(row)
    return out


def _build_lake(tmp):
    spec = {
        ("macro", "fred", "DGS10", False): lambda i: round(4.0 + 0.01 * i, 4),
        ("macro", "fred", "DGS2", False): lambda i: round(3.5 + 0.005 * i, 4),
        ("macro", "fred", "SOFR", False): lambda i: 5.0,
        ("macro", "alfred", "WALCL", True): lambda i: 7000000.0 + 1000 * i,
        ("macro", "alfred", "RRPONTSYD", True): lambda i: 2.0,
        ("macro", "alfred", "WTREGEN", True): lambda i: 800000.0 + 100 * i,
        ("macro", "alfred", "NFCI", True): lambda i: -0.5,
        ("macro", "alfred", "T5YIE", True): lambda i: round(2.3 + 0.001 * i, 4),
        ("macro", "alfred", "BAMLH0A0HYM2", True): lambda i: round(3.0 + 0.01 * i, 4),
        ("macro", "alfred", "BAMLC0A0CM", True): lambda i: round(1.0 + 0.005 * i, 4),
        ("vol", "cboe", "VIX", False): lambda i: round(15.0 + 0.1 * i, 4),
        ("vol", "cboe", "VIX3M", False): lambda i: round(16.0 + 0.1 * i, 4),
    }
    for (kind, prov, sid, vint), gen in spec.items():
        rows = _macro_rows(sid, gen, vintage=vint)
        path = os.path.join(tmp, kind, prov, sid, f"snap_{sid.lower()}", "part.jsonl")
        write_jsonl_rows(path, rows)


class TestMacroVolFeatures(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = self._tmp.name
        _build_lake(self.lake)
        self.summary = MV.compute_macro_vol_features(self.lake)
        self.latest = self.summary["latest"]

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_all_features_present(self) -> None:
        self.assertEqual(set(self.summary["feature_ids"]), EXPECTED_IDS)

    def test_yield_curve(self) -> None:
        expected = round(self.latest["dgs10_level"]["value"] - self.latest["dgs2_level"]["value"], 6)
        self.assertAlmostEqual(self.latest["yield_curve_10y_2y"]["value"], expected, places=6)

    def test_vix_term_slope(self) -> None:
        slope = self.latest["vix_term_structure_slope"]["value"]
        vix = self.latest["vix_level"]["value"]
        # VIX3M last = 16+0.1*69 = 22.9 ; VIX last = 15+0.1*69 = 21.9
        self.assertAlmostEqual(slope, 22.9 / 21.9 - 1.0, places=6)
        self.assertAlmostEqual(vix, 21.9, places=6)

    def test_net_liquidity_units(self) -> None:
        # WALCL_last - RRP_last*1000 - TGA_last = 7069000 - 2000 - 806900
        self.assertAlmostEqual(self.latest["net_liquidity_walcl_rrp_tga"]["value"],
                               7069000.0 - 2000.0 - 806900.0, places=2)

    def test_change_features_exist(self) -> None:
        for fid in ("dgs10_change_20d", "vix_change_20d", "breakeven_5y_change_63d",
                    "hy_oas_change_20d", "ig_oas_change_20d", "net_liquidity_change_4w"):
            self.assertIn(fid, self.latest)
            self.assertIsInstance(self.latest[fid]["value"], float)

    def test_pit_caveats(self) -> None:
        # FRED non-PIT, ALFRED PIT
        self.assertTrue(self.latest["dgs10_level"]["point_in_time_caveat"])      # fred non-PIT
        self.assertFalse(self.latest["net_liquidity_walcl_rrp_tga"]["point_in_time_caveat"])  # alfred PIT
        self.assertTrue(self.latest["vix_level"]["point_in_time_caveat"])        # cboe non-PIT

    def test_oas_limited_history(self) -> None:
        self.assertTrue(self.latest["hy_oas_level"]["limited_history"])
        self.assertTrue(self.latest["ig_oas_change_20d"]["limited_history"])

    def test_no_signal_no_regime(self) -> None:
        self.assertFalse(self.summary["is_trade_signal"])
        self.assertFalse(self.summary["uses_regime_classification"])

    def test_artifact_written_under_tempfile(self) -> None:
        out = os.path.join(self.lake, "features", "macro_vol.jsonl")
        s = MV.compute_macro_vol_features(self.lake, output_path=out)
        self.assertTrue(os.path.exists(out))
        self.assertEqual(s["feature_artifact_path"], out)

    def test_no_regime_import(self) -> None:
        import ast
        with open(MV.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module)
        self.assertFalse(any("regime" in n.lower() for n in names))


if __name__ == "__main__":
    unittest.main()
