"""End-to-end cross-asset expansion (Step 61) on a tempfile fake lake. No network."""
from __future__ import annotations

import ast
import json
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
from trading_lab.features import cross_asset as CA  # noqa: E402
from trading_lab.features.lake_loader import LakeLoadError  # noqa: E402

REQUIRED = ("SPY", "QQQ", "RSP", "HYG", "TLT", "SHY", "DBC")
CATALOGUE_IDS = {
    "spy_return_63d", "qqq_return_63d", "qqq_spy_relative_63d", "rsp_spy_relative_63d",
    "hyg_tlt_relative_63d", "shy_spy_relative_63d", "commodity_return_63d",
    "spy_price_above_sma200", "qqq_price_above_sma200",
}
SUPPORTING_IDS = {"rsp_return_63d", "hyg_return_63d", "tlt_return_63d", "shy_return_63d", "dbc_return_63d"}


def _rows(symbol, n=210):
    d0 = date(2025, 1, 1)
    out = []
    for i in range(n):
        d = (d0 + timedelta(days=i)).isoformat()
        c = 100.0 + i
        out.append({
            "instrument_id": f"tiingo:US:{symbol}", "date": d,
            "open": c, "high": c + 1, "low": c - 1, "close": c, "volume": 1000,
            "event_time": f"{d}T00:00:00+00:00", "known_at": "2026-06-09T09:48:00+00:00",
            "content_hash": "h",
        })
    return out


class TestRealCrossAssetExpansion(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        entries = []
        for sym in REQUIRED:
            path = os.path.join(self.tmp, f"{sym}.jsonl")
            write_jsonl_rows(path, _rows(sym))
            entries.append({"symbol": sym, "instrument_id": f"tiingo:US:{sym}",
                            "snapshot_id": f"snap_{sym.lower()}", "lake_path": path, "status": "ok"})
        self.manifest = os.path.join(self.tmp, "manifest.json")
        with open(self.manifest, "w", encoding="utf-8") as fh:
            json.dump({"instruments": entries}, fh)
        self.audit = self._audit("WARN")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _audit(self, status):
        path = os.path.join(self.tmp, f"audit_{status}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"overall_status": status}, fh)
        return path

    def test_end_to_end_writes_jsonl(self) -> None:
        out = os.path.join(self.tmp, "features", "cross_asset.jsonl")
        summary = CA.compute_cross_asset_features(self.manifest, self.audit, output_path=out)
        self.assertTrue(os.path.exists(out))
        self.assertTrue(os.path.abspath(out).startswith(os.path.abspath(self.tmp)))
        self.assertFalse(summary["is_trade_signal"])
        self.assertFalse(summary["uses_regime_classification"])

    def test_latest_contains_required_ids(self) -> None:
        summary = CA.compute_cross_asset_features(self.manifest, self.audit)
        ids = set(summary["feature_ids"])
        self.assertTrue(CATALOGUE_IDS.issubset(ids), msg=CATALOGUE_IDS - ids)
        self.assertTrue(SUPPORTING_IDS.issubset(ids), msg=SUPPORTING_IDS - ids)

    def test_supporting_features_documented(self) -> None:
        summary = CA.compute_cross_asset_features(self.manifest, self.audit)
        for sid in SUPPORTING_IDS:
            self.assertTrue(summary["latest"][sid]["supporting"])

    def test_relative_value_consistency(self) -> None:
        summary = CA.compute_cross_asset_features(self.manifest, self.audit)
        lat = summary["latest"]
        # qqq_spy_relative_63d == qqq_return_63d - spy_return_63d (within rounding)
        expected = round(lat["qqq_return_63d"]["value"] - lat["spy_return_63d"]["value"], 8)
        self.assertAlmostEqual(lat["qqq_spy_relative_63d"]["value"], expected, places=8)

    def test_audit_fail_rejected(self) -> None:
        with self.assertRaises(LakeLoadError):
            CA.compute_cross_asset_features(self.manifest, self._audit("FAIL"))

    def test_audit_warn_allowed(self) -> None:
        summary = CA.compute_cross_asset_features(self.manifest, self._audit("WARN"))
        self.assertEqual(summary["known_at_policy"], "fetch_time_as_known_at_mvp_non_pit")

    def test_no_regime_import(self) -> None:
        with open(CA.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=CA.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    names.add(node.module)
        self.assertFalse(any("regime" in n.lower() for n in names))


if __name__ == "__main__":
    unittest.main()
