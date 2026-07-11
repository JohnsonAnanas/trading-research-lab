"""Lake format layer: JSONL always; parquet only when pyarrow is installed.

Tests stay green whether or not pyarrow is present (optional tests skip cleanly).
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

from trading_lab.data.contracts import DailyOHLCVRaw  # noqa: E402
from trading_lab.data.lake_formats import (  # noqa: E402
    MissingOptionalDependency,
    infer_dataset_format,
    optional_dependency_available,
    read_dataset,
    rows_to_dicts,
    write_dataset,
    write_parquet_dataset,
)

PYARROW = optional_dependency_available("pyarrow")
PIT_FIELDS = ("known_at", "event_time", "ingest_time", "content_hash")


def _sample_rows() -> list[DailyOHLCVRaw]:
    return [
        DailyOHLCVRaw(
            instrument_id="stooq:US:SPY", date="2024-01-02",
            open=470.0, high=475.0, low=468.5, close=472.1, volume=85_000_000.0,
            currency="USD", source="stooq",
            event_time="2024-01-02T00:00:00+00:00",
            known_at="2026-06-08T00:00:00+00:00",
            ingest_time="2026-06-08T00:00:00+00:00",
            content_hash="hash_a",
        ),
        DailyOHLCVRaw(
            instrument_id="stooq:US:SPY", date="2024-01-03",
            open=471.5, high=473.2, low=469.0, close=470.3, volume=78_000_000.0,
            currency="USD", source="stooq",
            event_time="2024-01-03T00:00:00+00:00",
            known_at="2026-06-08T00:00:00+00:00",
            ingest_time="2026-06-08T00:00:00+00:00",
            content_hash="hash_b",
        ),
    ]


class TestLakeFormats(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_jsonl_roundtrip(self) -> None:
        rows = _sample_rows()
        path = os.path.join(self.dir, "part.jsonl")
        write_dataset(path, rows, format="jsonl")
        got = read_dataset(path, format="jsonl")
        self.assertEqual(got, rows_to_dicts(rows))

    def test_infer_jsonl(self) -> None:
        self.assertEqual(infer_dataset_format("a/b/part.jsonl"), "jsonl")

    def test_infer_parquet(self) -> None:
        self.assertEqual(infer_dataset_format("a/b/part.parquet"), "parquet")

    def test_infer_unknown_raises(self) -> None:
        with self.assertRaises(ValueError):
            infer_dataset_format("a/b/part.csv")

    def test_write_dataset_unknown_format_raises(self) -> None:
        with self.assertRaises(ValueError):
            write_dataset(os.path.join(self.dir, "x.bin"), _sample_rows(), format="bin")

    @unittest.skipIf(PYARROW, "pyarrow installed")
    def test_parquet_raises_when_pyarrow_absent(self) -> None:
        with self.assertRaises(MissingOptionalDependency):
            write_parquet_dataset(os.path.join(self.dir, "part.parquet"), _sample_rows())

    @unittest.skipUnless(PYARROW, "pyarrow not installed")
    def test_parquet_roundtrip(self) -> None:
        rows = _sample_rows()
        path = os.path.join(self.dir, "part.parquet")
        write_dataset(path, rows, format="parquet")
        got = read_dataset(path, format="parquet")
        self.assertEqual(len(got), len(rows))
        self.assertEqual(got[0]["instrument_id"], "stooq:US:SPY")

    def test_jsonl_preserves_pit_fields(self) -> None:
        rows = _sample_rows()
        path = os.path.join(self.dir, "part.jsonl")
        write_dataset(path, rows, format="jsonl")
        got = read_dataset(path, format="jsonl")
        for original, restored in zip(rows_to_dicts(rows), got):
            for field in PIT_FIELDS:
                self.assertEqual(restored[field], original[field])

    @unittest.skipUnless(PYARROW, "pyarrow not installed")
    def test_parquet_preserves_pit_fields(self) -> None:
        rows = _sample_rows()
        path = os.path.join(self.dir, "part.parquet")
        write_dataset(path, rows, format="parquet")
        got = read_dataset(path, format="parquet")
        for original, restored in zip(rows_to_dicts(rows), got):
            for field in PIT_FIELDS:
                self.assertEqual(restored[field], original[field])


if __name__ == "__main__":
    unittest.main()
