"""First real price-trend features (Step 59) on synthetic series. No network."""
from __future__ import annotations

import ast
import json
import math
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.lake import write_jsonl_rows  # noqa: E402
from trading_lab.features import lake_loader as LL  # noqa: E402
from trading_lab.features import price_trend as PT  # noqa: E402
from trading_lab.features.calculators import InsufficientHistoryError  # noqa: E402
from trading_lab.features.time_series import make_synthetic_series  # noqa: E402


def _series(symbol, values, start="2025-01-01", known_at_lag_days=0):
    s = make_synthetic_series(
        f"tiingo:US:{symbol}:close", start, values,
        source_snapshot_id=f"snap_tiingo_{symbol.lower()}", known_at_lag_days=known_at_lag_days,
    )
    return s


def _asof(series):
    return series.points[-1].date


class TestComputeSymbol(unittest.TestCase):
    def test_return_63d_value(self) -> None:
        vals = [100.0 + i for i in range(210)]
        s = _series("SPY", vals)
        res = PT.compute_price_trend_features_for_symbol(s, "SPY", _asof(s))
        ret = {v.feature_id: v for v in res.feature_values}["spy_return_63d"]
        expected = math.log(vals[-1] / vals[-1 - 63])
        self.assertAlmostEqual(ret.value, round(expected, 8), places=6)

    def test_price_above_sma200_true(self) -> None:
        s = _series("SPY", [100.0 + i for i in range(210)])  # ascending
        res = PT.compute_price_trend_features_for_symbol(s, "SPY", _asof(s))
        above = {v.feature_id: v for v in res.feature_values}["spy_price_above_sma200"]
        self.assertTrue(above.value)

    def test_price_above_sma200_false(self) -> None:
        s = _series("QQQ", [400.0 - i for i in range(210)])  # descending
        res = PT.compute_price_trend_features_for_symbol(s, "QQQ", _asof(s))
        above = {v.feature_id: v for v in res.feature_values}["qqq_price_above_sma200"]
        self.assertFalse(above.value)

    def test_insufficient_history_raises(self) -> None:
        s = _series("SPY", [100.0 + i for i in range(50)])  # < 201
        with self.assertRaises(InsufficientHistoryError):
            PT.compute_price_trend_features_for_symbol(s, "SPY", _asof(s))

    def test_known_at_after_asof_rejected(self) -> None:
        # all bars become known 10 days after their date; decide early -> nothing visible.
        s = _series("SPY", [100.0 + i for i in range(210)], known_at_lag_days=10)
        with self.assertRaises(InsufficientHistoryError):
            PT.compute_price_trend_features_for_symbol(s, "SPY", "2025-01-02")

    def test_feature_ids_match_step48(self) -> None:
        s = _series("SPY", [100.0 + i for i in range(210)])
        res = PT.compute_price_trend_features_for_symbol(s, "SPY", _asof(s))
        ids = {v.feature_id for v in res.feature_values}
        self.assertEqual(ids, {"spy_return_63d", "spy_price_above_sma200"})

    def test_not_a_trade_signal(self) -> None:
        s = _series("SPY", [100.0 + i for i in range(210)])
        res = PT.compute_price_trend_features_for_symbol(s, "SPY", _asof(s))
        self.assertFalse(res.is_trade_signal)

    def test_source_snapshot_preserved(self) -> None:
        s = _series("SPY", [100.0 + i for i in range(210)])
        res = PT.compute_price_trend_features_for_symbol(s, "SPY", _asof(s))
        self.assertEqual(res.source_snapshot_id, "snap_tiingo_spy")
        for v in res.feature_values:
            self.assertEqual(v.source_snapshot_id, "snap_tiingo_spy")
            self.assertTrue(v.metadata["point_in_time_caveat"])


class TestComputeSpyQqqSummary(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.manifest, self.audit = self._build_lake()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _ohlcv_rows(self, symbol, values, start_index=0):
        rows = []
        from datetime import date, timedelta
        d0 = date(2025, 1, 1)
        for i, v in enumerate(values):
            d = (d0 + timedelta(days=i)).isoformat()
            rows.append({
                "instrument_id": f"tiingo:US:{symbol}", "date": d,
                "open": v, "high": v + 1, "low": v - 1, "close": v, "volume": 1000,
                "event_time": f"{d}T00:00:00+00:00", "known_at": "2026-06-09T09:48:00+00:00",
                "content_hash": "h",
            })
        return rows

    def _build_lake(self):
        entries = []
        for sym in ("SPY", "QQQ"):
            path = os.path.join(self.tmp, f"{sym}.jsonl")
            write_jsonl_rows(path, self._ohlcv_rows(sym, [100.0 + i for i in range(210)]))
            entries.append({"symbol": sym, "instrument_id": f"tiingo:US:{sym}",
                            "snapshot_id": f"snap_tiingo_{sym.lower()}",
                            "lake_path": path, "status": "ok"})
        manifest = os.path.join(self.tmp, "manifest.json")
        with open(manifest, "w", encoding="utf-8") as fh:
            json.dump({"plan_id": "p", "provider": "tiingo", "instruments": entries}, fh)
        audit = os.path.join(self.tmp, "audit.json")
        with open(audit, "w", encoding="utf-8") as fh:
            json.dump({"overall_status": "WARN"}, fh)
        return manifest, audit

    def test_summary_and_artifact_under_tempfile(self) -> None:
        out = os.path.join(self.tmp, "features", "pt.jsonl")
        summary = PT.compute_spy_qqq_price_trend_features(self.manifest, self.audit, output_path=out)
        self.assertEqual(summary["symbols"], ["SPY", "QQQ"])
        self.assertFalse(summary["is_trade_signal"])
        self.assertFalse(summary["uses_regime_classification"])
        self.assertIn("spy_return_63d", summary["feature_ids"])
        self.assertIn("qqq_price_above_sma200", summary["feature_ids"])
        self.assertTrue(os.path.exists(out))
        self.assertTrue(os.path.abspath(out).startswith(os.path.abspath(self.tmp)))
        self.assertEqual(summary["known_at_policy"], "fetch_time_as_known_at_mvp_non_pit")

    def test_audit_fail_blocks_summary(self) -> None:
        bad = os.path.join(self.tmp, "audit_fail.json")
        with open(bad, "w", encoding="utf-8") as fh:
            json.dump({"overall_status": "FAIL"}, fh)
        with self.assertRaises(LL.LakeLoadError):
            PT.compute_spy_qqq_price_trend_features(self.manifest, bad)


class TestNoRegimeImport(unittest.TestCase):
    def _imported_modules(self, mod):
        with open(mod.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=mod.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names.add(node.module)
                names.update(a.name for a in node.names)
        return names

    def test_price_trend_does_not_import_regime(self) -> None:
        for mod in (PT, LL):
            imported = self._imported_modules(mod)
            self.assertFalse(
                any("regime" in n.lower() for n in imported),
                msg=f"{mod.__file__} imports regime: {[n for n in imported if 'regime' in n.lower()]}",
            )


if __name__ == "__main__":
    unittest.main()
