"""Data quality audit (Step 58) on synthetic rows. No real data, no network."""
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

from trading_lab.data.quality import (  # noqa: E402
    EXPECTED_KNOWN_AT_POLICY,
    FAIL,
    PASS,
    WARN,
    audit_ohlcv_rows,
    summarize,
)


def _row(date, close, *, o=None, h=None, l=None, c=None, volume=1000, content_hash="h"):
    close = float(close)
    o = close if o is None else o
    h = max(o, close) + 1 if h is None else h
    l = min(o, close) - 1 if l is None else l
    return {
        "instrument_id": "tiingo:US:SPY", "date": date,
        "open": o, "high": h, "low": l, "close": close, "volume": volume,
        "content_hash": content_hash,
    }


def _good_rows(n=6):
    base = ["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07", "2020-01-08", "2020-01-09"]
    return [_row(base[i], 100.0 + i) for i in range(n)]


class TestAuditRows(unittest.TestCase):
    def test_valid_rows_pass(self) -> None:
        res = audit_ohlcv_rows(_good_rows(), [], known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, PASS, msg=res.failures + res.warnings)
        self.assertEqual(res.row_count, 6)
        self.assertEqual(res.min_date, "2020-01-02")
        self.assertEqual(res.max_date, "2020-01-09")

    def test_duplicate_dates_fail(self) -> None:
        rows = _good_rows()
        rows.append(_row("2020-01-03", 105.0))
        res = audit_ohlcv_rows(rows, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, FAIL)
        self.assertGreater(res.duplicate_date_count, 0)

    def test_invalid_ohlc_fail(self) -> None:
        rows = _good_rows()
        rows.append(_row("2020-01-10", 100.0, o=100, h=90, l=80, c=100))  # high < open
        res = audit_ohlcv_rows(rows, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, FAIL)
        self.assertGreater(res.ohlc_violation_count, 0)

    def test_negative_volume_fail(self) -> None:
        rows = _good_rows()
        rows.append(_row("2020-01-10", 106.0, volume=-5))
        res = audit_ohlcv_rows(rows, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, FAIL)
        self.assertEqual(res.negative_volume_count, 1)

    def test_zero_volume_warn(self) -> None:
        rows = _good_rows()
        rows.append(_row("2020-01-10", 106.0, volume=0))
        res = audit_ohlcv_rows(rows, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, WARN)
        self.assertEqual(res.zero_volume_count, 1)

    def test_large_return_outlier_warn(self) -> None:
        rows = _good_rows()
        rows.append(_row("2020-01-10", 200.0))  # ~+38% jump vs ~105
        res = audit_ohlcv_rows(rows, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, WARN)
        self.assertGreaterEqual(res.return_outlier_count, 1)

    def test_missing_content_hash_fail(self) -> None:
        rows = _good_rows()
        rows[0]["content_hash"] = ""
        res = audit_ohlcv_rows(rows, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, FAIL)
        self.assertFalse(res.content_hash_present)

    def test_invalid_split_factor_fail(self) -> None:
        actions = [{"date": "2020-01-06", "divCash": 0.0, "splitFactor": 0.0}]
        res = audit_ohlcv_rows(_good_rows(), actions, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.status, FAIL)
        self.assertEqual(res.invalid_split_count, 1)

    def test_action_counts(self) -> None:
        actions = [
            {"date": "2020-01-03", "divCash": 1.4, "splitFactor": 1.0},
            {"date": "2020-01-06", "divCash": 0.0, "splitFactor": 2.0},
            {"date": "2020-01-07", "divCash": 0.0, "splitFactor": 1.0},
        ]
        res = audit_ohlcv_rows(_good_rows(), actions, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        self.assertEqual(res.action_count, 3)
        self.assertEqual(res.divcash_count, 1)
        self.assertEqual(res.split_count, 1)

    def test_known_at_policy_warns_when_unexpected(self) -> None:
        res = audit_ohlcv_rows(_good_rows(), known_at_policy="something_else")
        self.assertIn(res.status, (WARN, FAIL))
        self.assertTrue(any("known_at" in w for w in res.warnings))


class TestSummaryAndReports(unittest.TestCase):
    def test_summary_counts(self) -> None:
        good = audit_ohlcv_rows(_good_rows(), known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        bad_rows = _good_rows()
        bad_rows.append(_row("2020-01-03", 105.0))  # dup -> FAIL
        bad = audit_ohlcv_rows(bad_rows, known_at_policy=EXPECTED_KNOWN_AT_POLICY)
        ds = summarize([good, bad])
        self.assertEqual(ds.n_instruments, 2)
        self.assertEqual(ds.n_fail, 1)
        self.assertEqual(ds.overall_status, FAIL)

    def test_summary_all_pass(self) -> None:
        ds = summarize([audit_ohlcv_rows(_good_rows(), known_at_policy=EXPECTED_KNOWN_AT_POLICY)])
        self.assertEqual(ds.overall_status, PASS)

    def test_empty_dataset_fails(self) -> None:
        self.assertEqual(summarize([]).overall_status, FAIL)

    def test_json_report_no_token_no_raw_rows(self) -> None:
        ds = summarize([audit_ohlcv_rows(_good_rows(), known_at_policy=EXPECTED_KNOWN_AT_POLICY)])
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "audit.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(ds.to_dict(), fh)
            with open(path, encoding="utf-8") as fh:
                raw = fh.read()
        self.assertNotIn("token", raw.lower())
        self.assertNotIn("\"open\"", raw)  # no raw OHLCV rows leaked
        self.assertFalse(ds.to_dict()["is_trade_signal"])


if __name__ == "__main__":
    unittest.main()
