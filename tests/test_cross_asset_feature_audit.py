"""Independent audit of cross-asset features (Step 62). Synthetic rows, no network."""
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
from trading_lab.features import cross_asset_audit as CAA  # noqa: E402

POLICY = "fetch_time_as_known_at_mvp_non_pit"
SYMBOL_GEN = {
    "SPY": lambda i: 100.0 + i, "QQQ": lambda i: 200.0 + 2 * i, "RSP": lambda i: 150.0 + 1.5 * i,
    "HYG": lambda i: 80.0 - 0.1 * i, "TLT": lambda i: 90.0 - 0.2 * i,
    "SHY": lambda i: 110.0 + 0.01 * i, "DBC": lambda i: 70.0 + 0.5 * i,
}
N = 210


def _rows(symbol, n=N):
    d0 = date(2025, 1, 1)
    gen = SYMBOL_GEN[symbol]
    out = []
    for i in range(n):
        d = (d0 + timedelta(days=i)).isoformat()
        c = round(gen(i), 4)
        out.append({
            "instrument_id": f"tiingo:US:{symbol}", "date": d,
            "open": c, "high": c + 1, "low": c - 1, "close": c, "volume": 1000,
            "event_time": f"{d}T00:00:00+00:00", "known_at": "2026-06-09T09:48:00+00:00",
            "content_hash": "h",
        })
    return out


class TestManualFormulas(unittest.TestCase):
    def test_manual_log_return_known(self) -> None:
        rows = _rows("SPY")
        ref = rows[-1]["date"]
        self.assertAlmostEqual(CAA.manual_log_return(rows, ref, 63),
                               math.log((100.0 + 209) / (100.0 + 146)), places=10)

    def test_manual_relative(self) -> None:
        self.assertAlmostEqual(CAA.manual_relative(0.16, 0.08), 0.08)

    def test_manual_sma_excludes_current(self) -> None:
        rows = [{"date": f"2025-01-0{i+1}", "close": c} for i, c in enumerate([10, 10, 10, 100])]
        self.assertAlmostEqual(CAA.manual_sma(rows, "2025-01-04", 3, exclude_current=True), 10.0)


class TestAudit(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.rows_by_symbol = {}
        entries = []
        self.snaps = {}
        for sym in SYMBOL_GEN:
            rows = _rows(sym)
            self.rows_by_symbol[sym] = rows
            path = os.path.join(self.tmp, f"{sym}.jsonl")
            write_jsonl_rows(path, rows)
            snap = f"snap_{sym.lower()}"
            self.snaps[sym] = snap
            entries.append({"symbol": sym, "instrument_id": f"tiingo:US:{sym}",
                            "snapshot_id": snap, "lake_path": path, "status": "ok"})
        self.manifest = os.path.join(self.tmp, "manifest.json")
        with open(self.manifest, "w", encoding="utf-8") as fh:
            json.dump({"instruments": entries}, fh)
        self.ref = self.rows_by_symbol["SPY"][-1]["date"]

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _build_latest(self, *, caveat=True):
        mret = {s: CAA.manual_log_return(self.rows_by_symbol[s], self.ref, 63) for s in SYMBOL_GEN}
        lat = {}
        for fid, sym in CAA.RETURN_FEATURES.items():
            lat[fid] = {"value": round(mret[sym], 8), "value_type": "float",
                        "family": "price_trend", "supporting": sym not in ("SPY", "QQQ"),
                        "source_symbols": [sym], "source_snapshot_id": self.snaps[sym]}
        fams = {"qqq_spy_relative_63d": "leadership", "rsp_spy_relative_63d": "breadth",
                "hyg_tlt_relative_63d": "risk_appetite", "shy_spy_relative_63d": "risk_appetite"}
        for fid, (l, r) in CAA.RELATIVE_FEATURES.items():
            lat[fid] = {"value": round(mret[l] - mret[r], 8), "value_type": "float",
                        "family": fams[fid], "supporting": False, "source_symbols": [l, r],
                        "source_snapshot_id": f"{self.snaps[l]}+{self.snaps[r]}"}
        lat["commodity_return_63d"] = {"value": round(mret["DBC"], 8), "value_type": "float",
                                       "family": "inflation", "supporting": False,
                                       "source_symbols": ["DBC"], "source_snapshot_id": self.snaps["DBC"]}
        for fid, sym in CAA.SMA_BOOL_FEATURES.items():
            s = sorted(self.rows_by_symbol[sym], key=lambda r: r["date"])
            i = len(s) - 1
            sma = CAA.manual_sma(self.rows_by_symbol[sym], self.ref, 200)
            lat[fid] = {"value": float(s[i]["close"]) > sma, "value_type": "bool",
                        "family": "price_trend", "supporting": False,
                        "source_symbols": [sym], "source_snapshot_id": self.snaps[sym]}
        latest = {"asof_date": "2026-06-09", "reference_bar_date": self.ref,
                  "known_at_policy": POLICY, "point_in_time_caveat": caveat,
                  "feature_artifact_path": None, "latest": lat}
        path = os.path.join(self.tmp, "latest.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(latest, fh)
        return path, latest

    def _run(self, latest_path):
        return CAA.audit_cross_asset_features(self.manifest, latest_path)

    def test_passes_matching(self) -> None:
        path, _ = self._build_latest()
        res = self._run(path)
        self.assertEqual(res["overall_status"], CAA.WARN)
        self.assertEqual(res["n_fail"], 0)
        self.assertEqual(res["n_features"], 14)

    def test_commodity_alias_ok(self) -> None:
        path, _ = self._build_latest()
        res = self._run(path)
        comm = [c for c in res["checks"] if c["feature_id"] == "commodity_return_63d"][0]
        self.assertEqual(comm["status"], CAA.WARN)

    def test_fails_mismatched_return(self) -> None:
        path, latest = self._build_latest()
        latest["latest"]["spy_return_63d"]["value"] += 1e-3
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(latest, fh)
        self.assertEqual(self._run(path)["overall_status"], CAA.FAIL)

    def test_fails_mismatched_relative(self) -> None:
        path, latest = self._build_latest()
        latest["latest"]["qqq_spy_relative_63d"]["value"] += 1e-3
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(latest, fh)
        self.assertEqual(self._run(path)["overall_status"], CAA.FAIL)

    def test_fails_mismatched_commodity_alias(self) -> None:
        path, latest = self._build_latest()
        latest["latest"]["commodity_return_63d"]["value"] += 1e-3
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(latest, fh)
        self.assertEqual(self._run(path)["overall_status"], CAA.FAIL)

    def test_fails_mismatched_snapshot(self) -> None:
        path, latest = self._build_latest()
        latest["latest"]["spy_return_63d"]["source_snapshot_id"] = "wrong"
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(latest, fh)
        self.assertEqual(self._run(path)["overall_status"], CAA.FAIL)

    def test_fails_missing_caveat(self) -> None:
        path, _ = self._build_latest(caveat=False)
        self.assertEqual(self._run(path)["overall_status"], CAA.FAIL)

    def test_warns_non_pit(self) -> None:
        path, _ = self._build_latest()
        res = self._run(path)
        self.assertEqual(res["overall_status"], CAA.WARN)
        self.assertTrue(res["non_pit_documented"])


class TestIndependence(unittest.TestCase):
    def test_no_calculators_no_regime_import(self) -> None:
        with open(CAA.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=CAA.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names.add(node.module)
        self.assertFalse(any("calculators" in n.lower() for n in names))
        self.assertFalse(any("regime" in n.lower() for n in names))


if __name__ == "__main__":
    unittest.main()
