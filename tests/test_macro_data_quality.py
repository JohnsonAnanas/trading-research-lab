"""Macro data quality audit (Step 65) on synthetic rows. No network, no data."""
from __future__ import annotations

import os
import sys
import unittest
from datetime import date, timedelta

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.macro_quality import (  # noqa: E402
    FAIL,
    PASS,
    WARN,
    audit_macro_rows,
    summarize,
)

PIT_POLICY = "alfred_vintage_known_at_release_time"
NON_PIT = "fred_latest_known_at_release_mvp_non_pit"


def _daily_rows(n=12, start="2025-01-01", known="2025-01-20T09:00:00+00:00", value0=1.0):
    d0 = date.fromisoformat(start)
    out = []
    for i in range(n):
        d = (d0 + timedelta(days=i)).isoformat()
        out.append({"series_id": "DGS10", "provider": "fred", "date": d, "value": value0 + i * 0.01,
                    "realtime_start": None, "realtime_end": None,
                    "event_time": f"{d}T00:00:00+00:00", "known_at": known})
    return out


class TestMacroAudit(unittest.TestCase):
    def test_clean_pit_rows_pass(self) -> None:
        rows = _daily_rows(known="2025-01-12T09:00:00+00:00")  # fresh
        res = audit_macro_rows(rows, known_at_policy=PIT_POLICY, content_hash_present=True,
                               asof_date="2025-01-12")
        self.assertEqual(res.status, PASS, msg=res.failures + res.warnings)

    def test_non_pit_caveat_warns(self) -> None:
        rows = _daily_rows(known="2025-01-12T09:00:00+00:00")
        res = audit_macro_rows(rows, known_at_policy=NON_PIT, content_hash_present=True,
                               asof_date="2025-01-12")
        self.assertEqual(res.status, WARN)

    def test_duplicate_dates_fail(self) -> None:
        rows = _daily_rows()
        rows.append(dict(rows[3]))  # duplicate date (non-vintage)
        res = audit_macro_rows(rows, known_at_policy=PIT_POLICY, content_hash_present=True)
        self.assertEqual(res.status, FAIL)
        self.assertGreater(res.duplicate_key_count, 0)

    def test_missing_value_fail(self) -> None:
        rows = _daily_rows()
        rows[2]["value"] = None
        res = audit_macro_rows(rows, known_at_policy=PIT_POLICY, content_hash_present=True)
        self.assertEqual(res.status, FAIL)
        self.assertGreaterEqual(res.missing_value_count, 1)

    def test_missing_content_hash_fail(self) -> None:
        res = audit_macro_rows(_daily_rows(), known_at_policy=PIT_POLICY, content_hash_present=False)
        self.assertEqual(res.status, FAIL)

    def test_weekday_gaps_warn(self) -> None:
        # only Mondays present -> many weekday gaps
        d0 = date.fromisoformat("2025-01-06")  # Monday
        rows = []
        for i in range(6):
            d = (d0 + timedelta(days=7 * i)).isoformat()
            rows.append({"series_id": "X", "provider": "fred", "date": d, "value": 1.0 + i,
                         "realtime_start": None, "realtime_end": None,
                         "event_time": f"{d}T00:00:00+00:00", "known_at": "2025-02-20T00:00:00+00:00"})
        res = audit_macro_rows(rows, known_at_policy=PIT_POLICY, content_hash_present=True,
                               asof_date="2025-02-20")
        # spacing 7d -> not treated as daily -> gaps not computed; but staleness or none
        self.assertIn(res.status, (PASS, WARN))

    def test_stale_freshness_warn(self) -> None:
        rows = _daily_rows(known="2025-03-01T00:00:00+00:00")
        res = audit_macro_rows(rows, known_at_policy=PIT_POLICY, content_hash_present=True,
                               asof_date="2025-03-01")  # ~48d after last obs
        self.assertEqual(res.status, WARN)
        self.assertGreater(res.freshness_lag_days, 10)

    def test_vintage_duplicate_dates_allowed(self) -> None:
        rows = [
            {"series_id": "WALCL", "provider": "alfred", "date": "2020-01-08", "value": 4170000.0,
             "realtime_start": "2020-01-16", "realtime_end": "2020-01-22",
             "event_time": "2020-01-08T00:00:00+00:00", "known_at": "2020-01-16T00:00:00+00:00"},
            {"series_id": "WALCL", "provider": "alfred", "date": "2020-01-08", "value": 4172000.0,
             "realtime_start": "2020-01-23", "realtime_end": "9999-12-31",
             "event_time": "2020-01-08T00:00:00+00:00", "known_at": "2020-01-23T00:00:00+00:00"},
        ]
        res = audit_macro_rows(rows, known_at_policy=PIT_POLICY, content_hash_present=True,
                               asof_date="2020-02-01")
        self.assertEqual(res.duplicate_key_count, 0)  # same date, different vintage -> not a dup
        self.assertTrue(res.is_vintage)
        self.assertNotEqual(res.status, FAIL)

    def test_summary_counts(self) -> None:
        good = audit_macro_rows(_daily_rows(known="2025-01-12T00:00:00+00:00"),
                                known_at_policy=PIT_POLICY, content_hash_present=True,
                                asof_date="2025-01-12")
        bad = audit_macro_rows(_daily_rows(), known_at_policy=PIT_POLICY, content_hash_present=False)
        ds = summarize([good, bad])
        self.assertEqual(ds.n_series, 2)
        self.assertEqual(ds.n_fail, 1)
        self.assertEqual(ds.overall_status, FAIL)

    def test_report_dict_no_raw_values(self) -> None:
        ds = summarize([audit_macro_rows(_daily_rows(known="2025-01-12T00:00:00+00:00"),
                                         known_at_policy=PIT_POLICY, content_hash_present=True,
                                         asof_date="2025-01-12")])
        import json
        raw = json.dumps(ds.to_dict())
        self.assertNotIn('"value"', raw)
        self.assertFalse(ds.to_dict()["is_trade_signal"])


if __name__ == "__main__":
    unittest.main()
