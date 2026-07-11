"""Offline OHLCV ingestion: dry-run writes nothing; real run writes only to
caller-provided tempfiles (lake + registry). No network, no permanent DB.

Fixture is SYNTHETIC (tests/fixtures/stooq/spy_sample.csv).
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.contracts import compute_rows_hash  # noqa: E402
from trading_lab.data.ingestion.ohlcv import ingest_ohlcv_fixture_to_lake  # noqa: E402
from trading_lab.data.lake import read_jsonl_rows  # noqa: E402
from trading_lab.data.providers.stooq import parse_stooq_csv  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402

FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "stooq", "spy_sample.csv")


class TestOHLCVIngestionOffline(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _ingest(self, dry_run: bool):
        return ingest_ohlcv_fixture_to_lake(
            csv_path=FIXTURE, ticker="spy",
            lake_root=self.lake, registry_path=self.registry, dry_run=dry_run,
        )

    def test_dry_run_creates_no_files(self) -> None:
        res = self._ingest(dry_run=True)
        self.assertFalse(res.written)
        self.assertFalse(os.path.exists(self.registry))
        # lake dir not created in dry-run
        self.assertFalse(os.path.exists(self.lake))

    def test_dry_run_returns_plan(self) -> None:
        res = self._ingest(dry_run=True)
        self.assertEqual(res.row_count, 8)
        self.assertTrue(res.content_hash)
        self.assertTrue(res.snapshot_id.startswith("snap_stooq_"))
        self.assertEqual(res.instrument_id, "stooq:US:SPY")

    def test_write_creates_lake_file(self) -> None:
        res = self._ingest(dry_run=False)
        self.assertTrue(res.written)
        self.assertIsNotNone(res.lake_path)
        self.assertTrue(os.path.exists(res.lake_path))

    def test_write_creates_registry_with_source_and_snapshot(self) -> None:
        res = self._ingest(dry_run=False)
        self.assertTrue(os.path.exists(self.registry))
        store = RegistryStore(self.registry)
        try:
            src = store.get_source(res.source_id)
            snap = store.get_dataset_snapshot(res.snapshot_id)
            self.assertIsNotNone(src)
            # source_id is now the real catalogue id; the source carries Stooq.
            self.assertEqual(res.source_id, "stooq_ohlcv_mvp")
            self.assertEqual(src.provider, "stooq")
            self.assertIsNotNone(snap)
            self.assertEqual(snap.dataset_name, "ohlcv_daily_raw")
        finally:
            store.close()

    def test_jsonl_is_readable(self) -> None:
        res = self._ingest(dry_run=False)
        rows = read_jsonl_rows(res.lake_path)
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[0]["instrument_id"], "stooq:US:SPY")
        self.assertIn("open", rows[0])

    def test_dataset_path_under_lake_root(self) -> None:
        res = self._ingest(dry_run=False)
        self.assertTrue(os.path.abspath(res.lake_path).startswith(os.path.abspath(self.lake)))

    def test_registry_snapshot_hash_equals_rows_hash(self) -> None:
        rows_hash = compute_rows_hash(parse_stooq_csv(FIXTURE, ticker="spy"))
        res = self._ingest(dry_run=False)
        self.assertEqual(res.content_hash, rows_hash)
        store = RegistryStore(self.registry)
        try:
            snap = store.get_dataset_snapshot(res.snapshot_id)
            self.assertEqual(snap.content_hash, rows_hash)
        finally:
            store.close()

    def test_import_boundary_src_passes(self) -> None:
        checker = os.path.join(REPO_ROOT, "tools", "check_import_boundaries.py")
        res = subprocess.run(
            [sys.executable, checker, "src"], cwd=REPO_ROOT,
            capture_output=True, text=True,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
