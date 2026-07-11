"""Lake loader for real features (Step 59). Synthetic tempfile lake, no network."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.lake import write_jsonl_rows  # noqa: E402
from trading_lab.features.lake_loader import (  # noqa: E402
    LakeLoadError,
    ensure_quality_audit_allows_features,
    load_ohlcv_rows_from_manifest,
    rows_to_time_series,
)


def _row(date, close):
    return {
        "instrument_id": "tiingo:US:SPY", "date": date,
        "open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1000,
        "event_time": f"{date}T00:00:00+00:00", "known_at": "2026-06-09T09:48:00+00:00",
        "content_hash": "abc",
    }


def _write_manifest(tmp, entries):
    man = {"plan_id": "p", "provider": "tiingo", "instruments": entries}
    path = os.path.join(tmp, "manifest.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(man, fh)
    return path


class TestLakeLoader(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.spy_lake = os.path.join(self.tmp, "spy.jsonl")
        write_jsonl_rows(self.spy_lake, [_row("2020-01-02", 100.0), _row("2020-01-03", 101.0)])
        self.manifest = _write_manifest(self.tmp, [{
            "symbol": "SPY", "instrument_id": "tiingo:US:SPY",
            "snapshot_id": "snap_tiingo_abc", "lake_path": self.spy_lake, "status": "ok",
        }])

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_load_rows(self) -> None:
        rows = load_ohlcv_rows_from_manifest(self.manifest, ["SPY"])
        self.assertEqual(len(rows["SPY"]), 2)

    def test_missing_lake_file_raises(self) -> None:
        man = _write_manifest(self.tmp, [{
            "symbol": "QQQ", "instrument_id": "tiingo:US:QQQ",
            "snapshot_id": "s", "lake_path": os.path.join(self.tmp, "absent.jsonl"), "status": "ok",
        }])
        with self.assertRaises(LakeLoadError):
            load_ohlcv_rows_from_manifest(man, ["QQQ"])

    def test_unknown_symbol_raises(self) -> None:
        with self.assertRaises(LakeLoadError):
            load_ohlcv_rows_from_manifest(self.manifest, ["TLT"])

    def test_rows_to_time_series_preserves_fields(self) -> None:
        rows = load_ohlcv_rows_from_manifest(self.manifest, ["SPY"])["SPY"]
        series = rows_to_time_series("SPY", rows, source_snapshot_id="snap_tiingo_abc")
        p = series.points[0]
        self.assertEqual(p.known_at, "2026-06-09T09:48:00+00:00")
        self.assertEqual(p.event_time, "2020-01-02T00:00:00+00:00")
        self.assertEqual(p.source_snapshot_id, "snap_tiingo_abc")
        self.assertEqual(series.series_id, "tiingo:US:SPY:close")

    def test_audit_fail_rejects(self) -> None:
        audit = os.path.join(self.tmp, "audit_fail.json")
        with open(audit, "w", encoding="utf-8") as fh:
            json.dump({"overall_status": "FAIL"}, fh)
        with self.assertRaises(LakeLoadError):
            ensure_quality_audit_allows_features(audit)

    def test_audit_warn_allows(self) -> None:
        audit = os.path.join(self.tmp, "audit_warn.json")
        with open(audit, "w", encoding="utf-8") as fh:
            json.dump({"overall_status": "WARN"}, fh)
        self.assertEqual(ensure_quality_audit_allows_features(audit)["overall_status"], "WARN")


if __name__ == "__main__":
    unittest.main()
