"""Volatility data quality audit (Step 67) on synthetic rows. No network, no data."""
from __future__ import annotations

import os
import sys
import unittest
from datetime import date, timedelta

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.vol_quality import (  # noqa: E402
    FAIL,
    PASS,
    WARN,
    audit_vol_rows,
    summarize,
)

POLICY = "cboe_close_known_at_eod_mvp_non_pit"


def _rows(series="VIX", values=None, provider="cboe", start="2025-01-01",
          known="2025-01-13T00:00:00+00:00"):
    values = values or [15.0 + i for i in range(10)]
    d0 = date.fromisoformat(start)
    out = []
    for i, v in enumerate(values):
        d = (d0 + timedelta(days=i)).isoformat()
        out.append({"series_id": series, "provider": provider, "date": d, "value": v,
                    "event_time": f"{d}T00:00:00+00:00", "known_at": known})
    return out


class TestVolAudit(unittest.TestCase):
    def test_valid_vix_warn_or_pass(self) -> None:
        res = audit_vol_rows(_rows(known="2025-01-11T00:00:00+00:00"), known_at_policy="cboe_pit",
                             content_hash_present=True, asof_date="2025-01-11")
        self.assertIn(res.status, (PASS, WARN))
        self.assertNotEqual(res.status, FAIL)

    def test_nonpositive_fail(self) -> None:
        rows = _rows(values=[15.0, -1.0, 16.0])
        res = audit_vol_rows(rows, content_hash_present=True, asof_date="2025-01-03")
        self.assertEqual(res.status, FAIL)
        self.assertEqual(res.nonpositive_count, 1)

    def test_zero_fail(self) -> None:
        res = audit_vol_rows(_rows(values=[15.0, 0.0]), content_hash_present=True, asof_date="2025-01-02")
        self.assertEqual(res.status, FAIL)

    def test_duplicate_dates_fail(self) -> None:
        rows = _rows()
        rows.append(dict(rows[2]))
        res = audit_vol_rows(rows, content_hash_present=True, asof_date="2025-01-13")
        self.assertEqual(res.status, FAIL)
        self.assertGreater(res.duplicate_date_count, 0)

    def test_outlier_high_warn(self) -> None:
        rows = _rows(values=[15.0, 120.0, 16.0])
        res = audit_vol_rows(rows, content_hash_present=True, asof_date="2025-01-03")
        self.assertEqual(res.status, WARN)
        self.assertEqual(res.outlier_high_count, 1)

    def test_stale_warn(self) -> None:
        res = audit_vol_rows(_rows(known="2025-03-01T00:00:00+00:00"), content_hash_present=True,
                             asof_date="2025-03-01")
        self.assertEqual(res.status, WARN)
        self.assertGreater(res.freshness_lag_days, 10)

    def test_missing_content_hash_fail(self) -> None:
        res = audit_vol_rows(_rows(), content_hash_present=False, asof_date="2025-01-13")
        self.assertEqual(res.status, FAIL)

    def test_vix3m_missing_term_structure_unavailable(self) -> None:
        vix = audit_vol_rows(_rows("VIX", known="2025-01-11T00:00:00+00:00"),
                             content_hash_present=True, asof_date="2025-01-11")
        ds = summarize([vix])
        self.assertFalse(ds.term_structure_ready)
        self.assertFalse(ds.vix3m_available)
        self.assertNotEqual(ds.overall_status, FAIL)  # missing VIX3M is not a FAIL

    def test_both_present_term_structure_ready(self) -> None:
        vix = audit_vol_rows(_rows("VIX", known="2025-01-11T00:00:00+00:00"),
                             content_hash_present=True, asof_date="2025-01-11")
        vix3m = audit_vol_rows(_rows("VIX3M", values=[16.0 + i for i in range(10)],
                                     known="2025-01-11T00:00:00+00:00"),
                               content_hash_present=True, asof_date="2025-01-11")
        ds = summarize([vix, vix3m])
        self.assertTrue(ds.term_structure_ready)
        self.assertTrue(ds.vix3m_available)

    def test_fred_fallback_caveat_warn(self) -> None:
        res = audit_vol_rows(_rows(provider="fred", known="2025-01-11T00:00:00+00:00"),
                             content_hash_present=True, asof_date="2025-01-11")
        self.assertEqual(res.status, WARN)
        self.assertIn("FRED", res.source_caveat)


if __name__ == "__main__":
    unittest.main()
