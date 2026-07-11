"""ALFRED vintage quality audit (Step 66) on synthetic rows. No network, no data."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.alfred_quality import (  # noqa: E402
    FAIL,
    PASS,
    WARN,
    audit_alfred_rows,
    summarize,
)


def _obs(date_, rt_start, rt_end, value, provider="alfred"):
    return {"series_id": "WALCL", "provider": provider, "date": date_, "value": value,
            "realtime_start": rt_start, "realtime_end": rt_end,
            "event_time": f"{date_}T00:00:00+00:00", "known_at": f"{rt_start}T00:00:00+00:00"}


def _multi_vintage_rows():
    return [
        _obs("2020-01-01", "2020-01-09", "2020-01-15", 4150000.0),
        _obs("2020-01-08", "2020-01-16", "2020-01-22", 4170000.0),
        _obs("2020-01-08", "2020-01-23", "9999-12-31", 4172000.0),  # revision
        _obs("2020-01-22", "2020-01-30", "9999-12-31", 4205000.0),
    ]


class TestAlfredAudit(unittest.TestCase):
    def test_clean_multi_vintage_pass(self) -> None:
        res = audit_alfred_rows(_multi_vintage_rows(), content_hash_present=True, asof_date="2020-02-01")
        self.assertEqual(res.status, PASS, msg=res.failures + res.warnings)
        self.assertTrue(res.realtime_fields_present)
        self.assertEqual(res.n_dates_with_multiple_vintages, 1)
        self.assertEqual(res.realtime_start_min, "2020-01-09")

    def test_duplicate_vintage_key_fail(self) -> None:
        rows = _multi_vintage_rows()
        rows.append(dict(rows[0]))  # exact (date, realtime_start) dup
        res = audit_alfred_rows(rows, content_hash_present=True, asof_date="2020-02-01")
        self.assertEqual(res.status, FAIL)
        self.assertGreater(res.duplicate_vintage_key_count, 0)

    def test_missing_realtime_fail(self) -> None:
        rows = [_obs("2020-01-01", None, None, 4150000.0)]
        res = audit_alfred_rows(rows, content_hash_present=True, asof_date="2020-02-01")
        self.assertEqual(res.status, FAIL)
        self.assertFalse(res.realtime_fields_present)

    def test_fred_fallback_detected_fail(self) -> None:
        rows = [_obs("2020-01-01", "2020-01-09", "9999-12-31", 4150000.0, provider="fred")]
        res = audit_alfred_rows(rows, content_hash_present=True, asof_date="2020-02-01")
        self.assertEqual(res.status, FAIL)
        self.assertFalse(res.no_fred_fallback)

    def test_missing_content_hash_fail(self) -> None:
        res = audit_alfred_rows(_multi_vintage_rows(), content_hash_present=False, asof_date="2020-02-01")
        self.assertEqual(res.status, FAIL)

    def test_missing_value_warn(self) -> None:
        rows = _multi_vintage_rows()
        rows[1]["value"] = None
        res = audit_alfred_rows(rows, content_hash_present=True, asof_date="2020-02-01")
        self.assertEqual(res.status, WARN)
        self.assertGreaterEqual(res.missing_value_count, 1)

    def test_single_vintage_warn(self) -> None:
        rows = [
            _obs("2020-01-01", "2020-01-09", "9999-12-31", 4150000.0),
            _obs("2020-01-08", "2020-01-16", "9999-12-31", 4170000.0),
        ]
        res = audit_alfred_rows(rows, content_hash_present=True, asof_date="2020-02-01")
        self.assertEqual(res.status, WARN)
        self.assertEqual(res.n_dates_with_multiple_vintages, 0)

    def test_stale_freshness_warn(self) -> None:
        res = audit_alfred_rows(_multi_vintage_rows(), content_hash_present=True, asof_date="2020-06-01")
        self.assertEqual(res.status, WARN)
        self.assertGreater(res.latest_vintage_freshness_days, 21)

    def test_summary_counts_and_no_fallback_flag(self) -> None:
        good = audit_alfred_rows(_multi_vintage_rows(), content_hash_present=True, asof_date="2020-02-01")
        bad = audit_alfred_rows([_obs("2020-01-01", "2020-01-09", "x", 1.0, provider="fred")],
                                content_hash_present=True, asof_date="2020-02-01")
        ds = summarize([good, bad])
        self.assertEqual(ds.n_series, 2)
        self.assertEqual(ds.n_fail, 1)
        self.assertFalse(ds.to_dict()["no_fred_fallback_for_alfred"])

    def test_report_no_raw_values(self) -> None:
        import json
        ds = summarize([audit_alfred_rows(_multi_vintage_rows(), content_hash_present=True,
                                          asof_date="2020-02-01")])
        self.assertNotIn('"value"', json.dumps(ds.to_dict()))


if __name__ == "__main__":
    unittest.main()
