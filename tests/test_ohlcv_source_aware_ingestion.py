"""Source-aware OHLCV ingestion (Step 46E).

The ingestion is gated by the source policy (even in dry-run): only sources
approved as primary historical OHLCV pass. Stooq is accepted (fixture parser);
Tiingo passes policy but has no parser yet (NotImplementedError). Yahoo, Alpaca,
FRED/ALFRED and unknown providers are refused. Temp paths only — no network, no
permanent DB, no real data.

Fixture is SYNTHETIC (tests/fixtures/stooq/spy_sample.csv).
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.contracts import compute_rows_hash  # noqa: E402
from trading_lab.data.ingestion.ohlcv import ingest_ohlcv_fixture_to_lake  # noqa: E402
from trading_lab.data.providers.stooq import parse_stooq_csv  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402
from trading_lab.data.source_policy import (  # noqa: E402
    SourceNotAllowedError,
    SourceNotDeclaredError,
    SourcePolicyError,
)

FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "stooq", "spy_sample.csv")

# Hash of the synthetic fixture, independent of source policy (must match 46B).
EXPECTED_HASH = compute_rows_hash(parse_stooq_csv(FIXTURE, ticker="spy"))


class TestSourceAwareIngestion(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _ingest(self, dry_run, provider="stooq", source_id=None, usage="primary_historical"):
        return ingest_ohlcv_fixture_to_lake(
            csv_path=FIXTURE, ticker="spy",
            lake_root=self.lake, registry_path=self.registry,
            provider=provider, source_id=source_id, usage=usage, dry_run=dry_run,
        )

    # -- accept ------------------------------------------------------------- #
    def test_stooq_accepted_primary_historical(self) -> None:
        res = self._ingest(dry_run=True)
        self.assertEqual(res.source_id, "stooq_ohlcv_mvp")
        self.assertEqual(res.content_hash, EXPECTED_HASH)

    def test_hash_unchanged_vs_46b(self) -> None:
        res = self._ingest(dry_run=True)
        self.assertEqual(res.content_hash, EXPECTED_HASH)
        self.assertTrue(res.snapshot_id.startswith("snap_stooq_"))

    # -- refusals ----------------------------------------------------------- #
    def test_tiingo_accepted_by_policy_but_not_implemented(self) -> None:
        with self.assertRaises(NotImplementedError):
            self._ingest(dry_run=True, provider="tiingo")

    def test_yahoo_refused_as_primary(self) -> None:
        with self.assertRaises(SourceNotAllowedError):
            self._ingest(dry_run=True, provider="yahoo")

    def test_alpaca_refused_as_historical(self) -> None:
        with self.assertRaises(SourcePolicyError):
            self._ingest(dry_run=True, provider="alpaca")

    def test_fred_refused_for_ohlcv(self) -> None:
        with self.assertRaises(SourcePolicyError):
            self._ingest(dry_run=True, provider="fred")

    def test_alfred_refused_for_ohlcv(self) -> None:
        with self.assertRaises(SourcePolicyError):
            self._ingest(dry_run=True, provider="alfred")

    def test_unknown_provider_refused(self) -> None:
        with self.assertRaises(SourceNotDeclaredError):
            self._ingest(dry_run=True, provider="nope_unknown")

    def test_unknown_source_id_refused(self) -> None:
        with self.assertRaises(SourceNotDeclaredError):
            self._ingest(dry_run=True, source_id="no_such_source")

    def test_provider_source_mismatch_refused(self) -> None:
        with self.assertRaises(SourceNotAllowedError):
            self._ingest(dry_run=True, provider="stooq", source_id="tiingo_ohlcv_actions")

    # -- dry-run writes nothing -------------------------------------------- #
    def test_dry_run_creates_no_lake_no_registry(self) -> None:
        res = self._ingest(dry_run=True)
        self.assertFalse(res.written)
        self.assertFalse(os.path.exists(self.lake))
        self.assertFalse(os.path.exists(self.registry))

    # -- real write (tempfile) --------------------------------------------- #
    def test_write_creates_source_and_snapshot_with_catalogue_id(self) -> None:
        res = self._ingest(dry_run=False)
        self.assertTrue(res.written)
        self.assertEqual(res.source_id, "stooq_ohlcv_mvp")
        store = RegistryStore(self.registry)
        try:
            src = store.get_source("stooq_ohlcv_mvp")
            snap = store.get_dataset_snapshot(res.snapshot_id)
            self.assertIsNotNone(src)
            self.assertEqual(src.provider, "stooq")
            self.assertEqual(snap.source_id, "stooq_ohlcv_mvp")
        finally:
            store.close()

    def test_snapshot_metadata_source_aware(self) -> None:
        res = self._ingest(dry_run=False)
        store = RegistryStore(self.registry)
        try:
            meta = store.get_dataset_snapshot(res.snapshot_id).metadata
        finally:
            store.close()
        self.assertEqual(meta["survivorship_free"], False)
        self.assertEqual(meta["source_status"], "approved_mvp")
        self.assertEqual(meta["priority"], "P1")
        self.assertIn("risk_notes", meta)
        self.assertEqual(meta["usage"], "primary_historical")

    def test_content_hash_unchanged_after_write(self) -> None:
        res = self._ingest(dry_run=False)
        self.assertEqual(res.content_hash, EXPECTED_HASH)


if __name__ == "__main__":
    unittest.main()
