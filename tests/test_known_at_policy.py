"""known_at policy v0 (Step 73): availability lag + no-lookahead visibility."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.known_at_policy import (  # noqa: E402
    is_pit,
    is_visible,
    known_at_date,
    known_at_for,
)


class TestKnownAtPolicy(unittest.TestCase):
    def test_tiingo_next_day(self) -> None:
        self.assertEqual(known_at_for("tiingo", "2026-06-08"), "2026-06-09T00:00:00+00:00")
        self.assertEqual(known_at_date("tiingo", "2026-06-08").isoformat(), "2026-06-09")

    def test_fred_cboe_next_day(self) -> None:
        self.assertEqual(known_at_date("fred", "2026-06-05").isoformat(), "2026-06-06")
        self.assertEqual(known_at_date("cboe", "2026-06-08").isoformat(), "2026-06-09")

    def test_alfred_uses_realtime_start(self) -> None:
        self.assertEqual(known_at_for("alfred", "2026-06-03", "2026-06-04"),
                         "2026-06-04T00:00:00+00:00")
        self.assertEqual(known_at_date("alfred", "2026-06-03", "2026-06-04").isoformat(), "2026-06-04")

    def test_visibility_no_lookahead(self) -> None:
        # a bar dated D is NOT visible on D (only D+1) for tiingo
        self.assertFalse(is_visible("tiingo", "2026-06-08", "2026-06-08"))
        self.assertTrue(is_visible("tiingo", "2026-06-08", "2026-06-09"))
        # alfred visible from its realtime_start
        self.assertFalse(is_visible("alfred", "2026-06-03", "2026-06-03", "2026-06-04"))
        self.assertTrue(is_visible("alfred", "2026-06-03", "2026-06-04", "2026-06-04"))

    def test_pit_flags(self) -> None:
        self.assertTrue(is_pit("alfred"))
        self.assertFalse(is_pit("fred"))
        self.assertFalse(is_pit("tiingo"))

    def test_unknown_provider_raises(self) -> None:
        with self.assertRaises(ValueError):
            known_at_for("nope", "2026-06-08")


if __name__ == "__main__":
    unittest.main()
