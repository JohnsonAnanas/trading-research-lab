"""Independent audit of price-trend features (Step 60). Synthetic rows, no network."""
from __future__ import annotations

import ast
import json
import math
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
from trading_lab.features import audit as A  # noqa: E402

POLICY = "fetch_time_as_known_at_mvp_non_pit"


def _rows(symbol, closes, start="2025-01-01"):
    d0 = date.fromisoformat(start)
    out = []
    for i, c in enumerate(closes):
        d = (d0 + timedelta(days=i)).isoformat()
        out.append({
            "instrument_id": f"tiingo:US:{symbol}", "date": d,
            "open": c, "high": c + 1, "low": c - 1, "close": float(c), "volume": 1000,
            "event_time": f"{d}T00:00:00+00:00", "known_at": "2026-06-09T09:48:00+00:00",
            "content_hash": "h",
        })
    return out


class TestManualFormulas(unittest.TestCase):
    def test_manual_log_return_known_value(self) -> None:
        rows = _rows("SPY", [100.0 + i for i in range(70)])
        ref = rows[-1]["date"]
        val = A.manual_log_return_from_rows(rows, ref, 63)
        self.assertAlmostEqual(val, math.log((100.0 + 69) / (100.0 + 6)), places=10)

    def test_manual_sma_excludes_current(self) -> None:
        rows = _rows("SPY", [10, 10, 10, 100])
        ref = rows[-1]["date"]
        self.assertAlmostEqual(A.manual_sma_from_rows(rows, ref, 3, exclude_current=True), 10.0)

    def test_manual_sma_include_vs_exclude_differ(self) -> None:
        rows = _rows("SPY", [10, 10, 10, 100])
        ref = rows[-1]["date"]
        excl = A.manual_sma_from_rows(rows, ref, 3, exclude_current=True)
        incl = A.manual_sma_from_rows(rows, ref, 3, exclude_current=False)
        self.assertNotAlmostEqual(excl, incl)
        self.assertAlmostEqual(incl, (10 + 10 + 100) / 3)


class TestAudit(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.rows = _rows("SPY", [100.0 + i for i in range(210)])
        self.lake = os.path.join(self.tmp, "spy.jsonl")
        write_jsonl_rows(self.lake, self.rows)
        self.ref = self.rows[-1]["date"]
        self.manifest = self._manifest("snap_x")
        self.man_ret = A.manual_log_return_from_rows(self.rows, self.ref, 63)
        self.man_sma = A.manual_sma_from_rows(self.rows, self.ref, 200, exclude_current=True)
        self.c_ref = float(self.rows[-1]["close"])

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _manifest(self, snap):
        path = os.path.join(self.tmp, "manifest.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"instruments": [{"symbol": "SPY", "instrument_id": "tiingo:US:SPY",
                                        "snapshot_id": snap, "lake_path": self.lake,
                                        "status": "ok"}]}, fh)
        return path

    def _latest(self, *, ret=None, sma=None, snap="snap_x", caveat=True, policy=POLICY):
        latest = {
            "asof_date": "2026-06-09", "symbols": ["SPY"], "known_at_policy": policy,
            "point_in_time_caveat": caveat, "feature_artifact_path": None,
            "latest": {"SPY": {
                "return_63d": self.man_ret if ret is None else ret,
                "price_above_sma200": self.c_ref > self.man_sma,
                "sma200": self.man_sma if sma is None else sma,
                "latest_close": self.c_ref, "reference_bar_date": self.ref,
                "source_snapshot_id": snap,
            }},
        }
        path = os.path.join(self.tmp, "latest.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(latest, fh)
        return path

    def test_audit_passes_matching(self) -> None:
        res = A.audit_price_trend_feature_values(self.manifest, self._latest())
        self.assertEqual(res["overall_status"], A.WARN)  # values match; non-PIT -> WARN
        self.assertFalse(any(f["status"] == A.FAIL for f in res["features"]))

    def test_audit_fails_return_mismatch(self) -> None:
        res = A.audit_price_trend_feature_values(self.manifest, self._latest(ret=self.man_ret + 1e-3))
        self.assertEqual(res["overall_status"], A.FAIL)

    def test_audit_fails_sma_mismatch(self) -> None:
        res = A.audit_price_trend_feature_values(self.manifest, self._latest(sma=self.man_sma + 1.0))
        self.assertEqual(res["overall_status"], A.FAIL)

    def test_audit_fails_snapshot_mismatch(self) -> None:
        res = A.audit_price_trend_feature_values(self.manifest, self._latest(snap="wrong"))
        self.assertEqual(res["overall_status"], A.FAIL)

    def test_audit_warns_non_pit_caveat(self) -> None:
        res = A.audit_price_trend_feature_values(self.manifest, self._latest())
        self.assertEqual(res["overall_status"], A.WARN)
        self.assertTrue(res["non_pit_documented"])

    def test_audit_fails_missing_caveat(self) -> None:
        res = A.audit_price_trend_feature_values(self.manifest, self._latest(caveat=False))
        self.assertEqual(res["overall_status"], A.FAIL)

    def test_reports_have_no_raw_series(self) -> None:
        res = A.audit_price_trend_feature_values(self.manifest, self._latest())
        raw = json.dumps(res)
        self.assertNotIn('"open"', raw)
        self.assertNotIn('"high"', raw)
        # recalc rows are summaries only
        for r in res["recalc_rows"]:
            self.assertNotIn("open", r)


class TestNoRegimeImport(unittest.TestCase):
    def test_audit_module_no_regime_import(self) -> None:
        with open(A.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=A.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names.add(node.module)
        self.assertFalse(any("regime" in n.lower() for n in names))
        self.assertFalse(any("calculators" in n.lower() for n in names))  # independence


if __name__ == "__main__":
    unittest.main()
