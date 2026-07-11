"""OHLCV contract validation + hashing helpers. Stdlib only.

The fixture values used here are SYNTHETIC (not downloaded market data).
"""
from __future__ import annotations

import dataclasses
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.contracts import (  # noqa: E402
    DailyOHLCVRaw,
    compute_rows_hash,
    normalize_ticker,
    validate_known_at_not_before_event_time,
    validate_ohlcv_bar,
)


def _valid_bar(**over) -> DailyOHLCVRaw:
    base = dict(
        instrument_id="stooq:US:SPY",
        date="2024-01-02",
        open=470.0, high=475.0, low=468.5, close=472.1, volume=85_000_000.0,
        currency="USD", source="stooq",
        event_time="2024-01-02T00:00:00+00:00",
        known_at="2026-06-08T00:00:00+00:00",
        ingest_time="2026-06-08T00:00:00+00:00",
    )
    base.update(over)
    return DailyOHLCVRaw(**base)


class TestOHLCVContracts(unittest.TestCase):
    def test_accepts_valid_bar(self) -> None:
        validate_ohlcv_bar(_valid_bar())  # must not raise

    def test_rejects_negative_price(self) -> None:
        with self.assertRaises(ValueError):
            validate_ohlcv_bar(_valid_bar(open=-1.0))

    def test_rejects_incoherent_high(self) -> None:
        with self.assertRaises(ValueError):
            validate_ohlcv_bar(_valid_bar(high=400.0))  # below open/close/low

    def test_rejects_incoherent_low(self) -> None:
        with self.assertRaises(ValueError):
            validate_ohlcv_bar(_valid_bar(low=500.0))  # above open/close/high

    def test_rejects_known_at_before_event_time(self) -> None:
        bad = _valid_bar(known_at="2024-01-01T00:00:00+00:00")
        with self.assertRaises(ValueError):
            validate_known_at_not_before_event_time(bad)
        with self.assertRaises(ValueError):
            validate_ohlcv_bar(bad)

    def test_compute_rows_hash_deterministic(self) -> None:
        a = [_valid_bar(), _valid_bar(date="2024-01-03", close=470.3)]
        b = [_valid_bar(), _valid_bar(date="2024-01-03", close=470.3)]
        self.assertEqual(compute_rows_hash(a), compute_rows_hash(b))
        c = [_valid_bar(close=999.0)]
        self.assertNotEqual(compute_rows_hash(a), compute_rows_hash(c))

    def test_rows_hash_ignores_ingest_time(self) -> None:
        # known_at/ingest_time differ but market-data content is identical.
        a = [_valid_bar(ingest_time="2026-06-08T00:00:00+00:00")]
        b = [_valid_bar(ingest_time="2026-07-01T12:00:00+00:00")]
        self.assertEqual(compute_rows_hash(a), compute_rows_hash(b))

    def test_normalize_ticker(self) -> None:
        self.assertEqual(normalize_ticker("  spy "), "SPY")
        self.assertEqual(normalize_ticker("qqq"), "QQQ")


if __name__ == "__main__":
    unittest.main()
