"""Static data-source definitions: completeness, uniqueness, validation, policy.

No fetch, no data — pure declarations.
"""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.sources import (  # noqa: E402
    all_source_definitions,
    get_source_definition,
    source_definitions_by_priority,
    source_definitions_by_type,
    validate_source_definition,
)


class TestDataSources(unittest.TestCase):
    def test_at_least_ten_sources(self) -> None:
        self.assertGreaterEqual(len(all_source_definitions()), 10)

    def test_source_ids_unique(self) -> None:
        ids = [s.source_id for s in all_source_definitions()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_all_pass_validation(self) -> None:
        for s in all_source_definitions():
            with self.subTest(source=s.source_id):
                validate_source_definition(s)  # must not raise

    def test_get_stooq(self) -> None:
        s = get_source_definition("stooq_ohlcv_mvp")
        self.assertEqual(s.provider, "stooq")
        self.assertEqual(s.source_type, "ohlcv")

    def test_unknown_source_id_raises(self) -> None:
        with self.assertRaises(KeyError):
            get_source_definition("does_not_exist")

    def test_yahoo_is_crosscheck_or_rejected(self) -> None:
        y = get_source_definition("yahoo_crosscheck")
        self.assertIn(y.status, {"cross_check_only", "rejected_primary"})

    def test_alpaca_not_approved_mvp(self) -> None:
        a = get_source_definition("alpaca_execution_reference")
        self.assertNotEqual(a.status, "approved_mvp")

    def test_norgate_or_crsp_survivorship_free(self) -> None:
        norgate = get_source_definition("norgate_survivorship_free")
        crsp = get_source_definition("crsp_gold_standard")
        self.assertTrue(norgate.survivorship_free or crsp.survivorship_free)

    def test_alfred_is_pit_and_revisionable(self) -> None:
        a = get_source_definition("alfred_macro_vintage")
        self.assertTrue(a.point_in_time_support)
        self.assertTrue(a.revision_support)

    def test_stooq_not_survivorship_free_with_documented_risk(self) -> None:
        s = get_source_definition("stooq_ohlcv_mvp")
        self.assertFalse(s.survivorship_free)
        self.assertTrue(s.risk_notes.strip())
        self.assertIn("limitation", s.risk_notes.lower())

    def test_accessors_by_priority_and_type(self) -> None:
        self.assertTrue(all(s.priority == "P1" for s in source_definitions_by_priority("P1")))
        self.assertTrue(all(s.source_type == "macro" for s in source_definitions_by_type("macro")))


if __name__ == "__main__":
    unittest.main()
