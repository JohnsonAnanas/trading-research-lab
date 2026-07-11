"""Source policy gate (Step 46E): pure policy over the static catalogue.

No fetch, no data, no DB. Only checks which sources are allowed as primary
historical OHLCV and that refusals raise the precise error.
"""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.source_policy import (  # noqa: E402
    SourceNotAllowedError,
    SourceNotDeclaredError,
    SourcePolicyError,
    SourceTypeMismatchError,
    allowed_for_primary_historical_ohlcv,
    resolve_source_for_provider,
    source_definition_to_ingestion_metadata,
    validate_source_for_ohlcv_ingestion,
)
from trading_lab.data.sources import get_source_definition  # noqa: E402


class TestResolveProvider(unittest.TestCase):
    def test_stooq_resolves_to_mvp_source(self) -> None:
        defn = resolve_source_for_provider("stooq")
        self.assertEqual(defn.source_id, "stooq_ohlcv_mvp")

    def test_tiingo_resolves(self) -> None:
        self.assertEqual(
            resolve_source_for_provider("tiingo").source_id, "tiingo_ohlcv_actions"
        )

    def test_unknown_provider_refused(self) -> None:
        with self.assertRaises(SourceNotDeclaredError):
            resolve_source_for_provider("definitely_not_a_provider")

    def test_fred_resolves_to_non_ohlcv_first(self) -> None:
        # fred has two (non-OHLCV) sources; resolution returns a definition so the
        # type check downstream can refuse it precisely.
        defn = resolve_source_for_provider("fred")
        self.assertEqual(defn.provider, "fred")
        self.assertNotEqual(defn.source_type, "ohlcv")


class TestValidatePrimaryHistorical(unittest.TestCase):
    def test_stooq_accepted(self) -> None:
        defn = validate_source_for_ohlcv_ingestion("stooq_ohlcv_mvp")
        self.assertEqual(defn.source_id, "stooq_ohlcv_mvp")
        self.assertTrue(allowed_for_primary_historical_ohlcv(defn))

    def test_tiingo_accepted_by_policy(self) -> None:
        # Policy says yes (approved_mvp ohlcv); the parser is a separate concern.
        defn = validate_source_for_ohlcv_ingestion("tiingo_ohlcv_actions")
        self.assertEqual(defn.provider, "tiingo")

    def test_norgate_accepted_robust(self) -> None:
        defn = validate_source_for_ohlcv_ingestion("norgate_survivorship_free")
        self.assertTrue(allowed_for_primary_historical_ohlcv(defn))

    def test_yahoo_refused_as_primary(self) -> None:
        with self.assertRaises(SourceNotAllowedError):
            validate_source_for_ohlcv_ingestion("yahoo_crosscheck")

    def test_alpaca_refused_as_historical(self) -> None:
        # execution_reference type -> type mismatch (subclass of SourcePolicyError).
        with self.assertRaises(SourcePolicyError):
            validate_source_for_ohlcv_ingestion("alpaca_execution_reference")

    def test_crsp_reference_only_refused(self) -> None:
        with self.assertRaises(SourceNotAllowedError):
            validate_source_for_ohlcv_ingestion("crsp_gold_standard")

    def test_fred_refused_for_ohlcv(self) -> None:
        with self.assertRaises(SourceTypeMismatchError):
            validate_source_for_ohlcv_ingestion("fred_macro_latest")

    def test_alfred_refused_for_ohlcv(self) -> None:
        with self.assertRaises(SourceTypeMismatchError):
            validate_source_for_ohlcv_ingestion("alfred_macro_vintage")

    def test_unknown_source_refused(self) -> None:
        with self.assertRaises(SourceNotDeclaredError):
            validate_source_for_ohlcv_ingestion("no_such_source")

    def test_unsupported_usage_refused(self) -> None:
        with self.assertRaises(SourcePolicyError):
            validate_source_for_ohlcv_ingestion("stooq_ohlcv_mvp", usage="weird_usage")


class TestAllowedPredicate(unittest.TestCase):
    def test_predicate_matches_expectations(self) -> None:
        expected = {
            "stooq_ohlcv_mvp": True,
            "tiingo_ohlcv_actions": True,
            "norgate_survivorship_free": True,
            "crsp_gold_standard": False,      # reference_only
            "yahoo_crosscheck": False,        # cross_check_only + deny provider
            "alpaca_execution_reference": False,  # wrong type
            "fred_macro_latest": False,       # macro
            "alfred_macro_vintage": False,    # macro
        }
        for sid, ok in expected.items():
            defn = get_source_definition(sid)
            self.assertEqual(
                allowed_for_primary_historical_ohlcv(defn), ok, msg=sid
            )


class TestIngestionMetadata(unittest.TestCase):
    def test_metadata_carries_status_and_survivorship(self) -> None:
        defn = get_source_definition("stooq_ohlcv_mvp")
        meta = source_definition_to_ingestion_metadata(defn)
        self.assertEqual(meta["source_status"], "approved_mvp")
        self.assertEqual(meta["priority"], "P1")
        self.assertFalse(meta["survivorship_free"])
        self.assertIn("risk_notes", meta)
        self.assertEqual(meta["point_in_time_support"], False)


if __name__ == "__main__":
    unittest.main()
