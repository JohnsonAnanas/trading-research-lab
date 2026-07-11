"""US market calendar skeleton (Step 107): weekends, holidays, next-session visibility."""
from __future__ import annotations

import os
import sys
import unittest
from datetime import date

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.market_calendar import (  # noqa: E402
    close_known_at_session,
    is_close_visible,
    is_trading_day,
    next_trading_day,
)


class TestMarketCalendar(unittest.TestCase):
    def test_weekend_not_trading(self) -> None:
        self.assertFalse(is_trading_day(date(2024, 1, 6)))   # Saturday
        self.assertFalse(is_trading_day(date(2024, 1, 7)))   # Sunday
        self.assertTrue(is_trading_day(date(2024, 1, 8)))    # Monday

    def test_holiday_not_trading(self) -> None:
        self.assertFalse(is_trading_day(date(2024, 12, 25)))  # Christmas
        self.assertFalse(is_trading_day(date(2024, 1, 1)))    # New Year
        self.assertFalse(is_trading_day(date(2023, 6, 19)))   # Juneteenth

    def test_close_known_next_valid_session(self) -> None:
        # Friday close known next Monday
        self.assertEqual(close_known_at_session(date(2024, 12, 20)), date(2024, 12, 23))
        # close before Christmas (Tue 12-24) known Thu 12-26 (skips 12-25 holiday)
        self.assertEqual(close_known_at_session(date(2024, 12, 24)), date(2024, 12, 26))

    def test_no_same_day_lookahead(self) -> None:
        d = date(2024, 6, 10)  # Monday
        self.assertFalse(is_close_visible(d, d))                       # not visible same day
        self.assertTrue(is_close_visible(d, next_trading_day(d)))      # visible next session

    def test_holiday_close_visible_after_holiday(self) -> None:
        # Tuesday 2024-12-24 close not visible on the Christmas holiday, visible 12-26
        self.assertFalse(is_close_visible(date(2024, 12, 24), date(2024, 12, 25)))
        self.assertTrue(is_close_visible(date(2024, 12, 24), date(2024, 12, 26)))


if __name__ == "__main__":
    unittest.main()
