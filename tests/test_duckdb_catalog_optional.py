"""Optional DuckDB catalog: present -> query local files; absent -> clean raise.

Stays green whether or not duckdb is installed. No permanent .duckdb file.
"""
from __future__ import annotations

import glob
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.contracts import DailyOHLCVRaw  # noqa: E402
from trading_lab.data.duckdb_catalog import (  # noqa: E402
    count_rows,
    describe_dataset,
    duckdb_available,
    query_dataset,
)
from trading_lab.data.lake_formats import (  # noqa: E402
    MissingOptionalDependency,
    optional_dependency_available,
    write_dataset,
)

DUCKDB = duckdb_available()
PYARROW = optional_dependency_available("pyarrow")


def _rows() -> list[DailyOHLCVRaw]:
    return [
        DailyOHLCVRaw(
            instrument_id="stooq:US:SPY", date=f"2024-01-0{i}",
            open=470.0 + i, high=475.0 + i, low=468.0 + i, close=472.0 + i,
            volume=80_000_000.0, currency="USD", source="stooq",
            event_time=f"2024-01-0{i}T00:00:00+00:00",
            known_at="2026-06-08T00:00:00+00:00",
            ingest_time="2026-06-08T00:00:00+00:00",
            content_hash=f"h{i}",
        )
        for i in range(1, 4)
    ]


class TestDuckDBCatalogOptional(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = self._tmp.name

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_duckdb_available_returns_bool(self) -> None:
        self.assertIsInstance(duckdb_available(), bool)

    @unittest.skipIf(DUCKDB, "duckdb installed")
    def test_query_raises_when_duckdb_absent(self) -> None:
        path = os.path.join(self.dir, "part.jsonl")
        write_dataset(path, _rows(), format="jsonl")
        with self.assertRaises(MissingOptionalDependency):
            query_dataset(path)

    @unittest.skipUnless(DUCKDB, "duckdb not installed")
    def test_count_rows_jsonl(self) -> None:
        path = os.path.join(self.dir, "part.jsonl")
        write_dataset(path, _rows(), format="jsonl")
        self.assertEqual(count_rows(path), 3)

    @unittest.skipUnless(DUCKDB and PYARROW, "needs duckdb + pyarrow")
    def test_describe_parquet(self) -> None:
        path = os.path.join(self.dir, "part.parquet")
        write_dataset(path, _rows(), format="parquet")
        desc = describe_dataset(path)
        self.assertEqual(desc["row_count"], 3)
        self.assertIn("instrument_id", desc["columns"])
        self.assertEqual(desc["format"], "parquet")

    @unittest.skipUnless(DUCKDB, "duckdb not installed")
    def test_no_permanent_duckdb_file(self) -> None:
        path = os.path.join(self.dir, "part.jsonl")
        write_dataset(path, _rows(), format="jsonl")
        count_rows(path)
        self.assertEqual(glob.glob(os.path.join(self.dir, "**", "*.duckdb"), recursive=True), [])


if __name__ == "__main__":
    unittest.main()
