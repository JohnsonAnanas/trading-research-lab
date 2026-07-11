"""Ingestion honors output_format: JSONL default; parquet only with pyarrow.

dry-run never writes (and never needs pyarrow). content_hash is identical across
storage formats. Temp paths only.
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

from trading_lab.data.ingestion.ohlcv import ingest_ohlcv_fixture_to_lake  # noqa: E402
from trading_lab.data.lake_formats import optional_dependency_available  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402

PYARROW = optional_dependency_available("pyarrow")
FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "stooq", "spy_sample.csv")


class TestOHLCVIngestionFormats(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _ingest(self, dry_run: bool, output_format: str):
        return ingest_ohlcv_fixture_to_lake(
            csv_path=FIXTURE, ticker="spy",
            lake_root=self.lake, registry_path=self.registry,
            dry_run=dry_run, output_format=output_format,
        )

    def _snapshot_meta(self, res):
        store = RegistryStore(self.registry)
        try:
            return store.get_dataset_snapshot(res.snapshot_id).metadata
        finally:
            store.close()

    def test_dry_run_ignores_format_no_write(self) -> None:
        # parquet requested but dry-run must not write nor require pyarrow.
        res = self._ingest(dry_run=True, output_format="parquet")
        self.assertFalse(res.written)
        self.assertFalse(os.path.exists(self.lake))
        self.assertFalse(os.path.exists(self.registry))

    def test_write_jsonl_part(self) -> None:
        res = self._ingest(dry_run=False, output_format="jsonl")
        self.assertTrue(res.written)
        self.assertTrue(res.lake_path.endswith("part.jsonl"))
        self.assertTrue(os.path.exists(res.lake_path))

    def test_registry_storage_format_jsonl(self) -> None:
        res = self._ingest(dry_run=False, output_format="jsonl")
        meta = self._snapshot_meta(res)
        self.assertEqual(meta["storage_format"], "jsonl")
        self.assertEqual(meta["file_name"], "part.jsonl")

    @unittest.skipUnless(PYARROW, "pyarrow not installed")
    def test_write_parquet_part(self) -> None:
        res = self._ingest(dry_run=False, output_format="parquet")
        self.assertTrue(res.written)
        self.assertTrue(res.lake_path.endswith("part.parquet"))
        self.assertTrue(os.path.exists(res.lake_path))

    @unittest.skipUnless(PYARROW, "pyarrow not installed")
    def test_registry_storage_format_parquet(self) -> None:
        res = self._ingest(dry_run=False, output_format="parquet")
        meta = self._snapshot_meta(res)
        self.assertEqual(meta["storage_format"], "parquet")
        self.assertEqual(meta["file_name"], "part.parquet")

    def test_content_hash_same_across_formats(self) -> None:
        # dry-run only -> no write, no pyarrow needed; hash is format-independent.
        jsonl = self._ingest(dry_run=True, output_format="jsonl")
        parquet = self._ingest(dry_run=True, output_format="parquet")
        self.assertEqual(jsonl.content_hash, parquet.content_hash)
        self.assertEqual(jsonl.snapshot_id, parquet.snapshot_id)

    def test_dataset_path_under_lake_root(self) -> None:
        res = self._ingest(dry_run=False, output_format="jsonl")
        self.assertTrue(
            os.path.abspath(res.lake_path).startswith(os.path.abspath(self.lake))
        )


if __name__ == "__main__":
    unittest.main()
