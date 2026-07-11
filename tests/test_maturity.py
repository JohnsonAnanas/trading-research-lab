"""H09 event-maturity tracking (Steps 132-133). Calendar-only, no returns."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.research.backtest.maturity import (  # noqa: E402
    episode_maturity,
    forward_complete_date,
    group_episodes,
    maturity_table,
)


class TestMaturity(unittest.TestCase):
    def test_group_consecutive_runs(self) -> None:
        ordered = ["2026-05-13", "2026-05-14", "2026-05-15", "2026-05-18", "2026-05-19"]
        active = {"2026-05-13", "2026-05-14", "2026-05-18", "2026-05-19"}
        eps = group_episodes(ordered, active)
        self.assertEqual(len(eps), 2)
        self.assertEqual(eps[0]["dates"], ["2026-05-13", "2026-05-14"])
        self.assertEqual(eps[1]["start"], "2026-05-18")

    def test_forward_complete_skips_weekends(self) -> None:
        # entry = next session after Wed 2026-05-13 = Thu 05-14; +2 sessions -> Mon 05-18
        self.assertEqual(forward_complete_date("2026-05-13", 2), "2026-05-18")

    def test_pending_vs_measurable(self) -> None:
        ep = {"start": "2026-06-01", "end": "2026-06-04", "dates": ["2026-06-04"], "n": 1}
        m = episode_maturity(ep, horizon=21, last_data_date="2026-06-08")
        self.assertEqual(m["status"], "pending")          # forward window not complete yet
        self.assertGreater(m["earliest_forward_complete_date"], "2026-06-08")

        old = {"start": "2025-02-03", "end": "2025-02-05", "dates": ["2025-02-05"], "n": 1}
        m2 = episode_maturity(old, horizon=21, last_data_date="2026-06-08")
        self.assertEqual(m2["status"], "measurable")      # plenty of forward data exists

    def test_maturity_table(self) -> None:
        # inactive 2026-05-15 between the two active runs -> two episodes
        ordered = ["2026-05-13", "2026-05-14", "2026-05-15", "2026-06-01"]
        active = {"2026-05-13", "2026-05-14", "2026-06-01"}
        tbl = maturity_table(ordered, active, 21, "2026-06-08")
        self.assertEqual(len(tbl), 2)
        self.assertTrue(all(r["status"] == "pending" for r in tbl))


if __name__ == "__main__":
    unittest.main()
