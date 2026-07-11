"""Registry schema: tables created, foreign_keys ON, initial version, idempotent.

Uses a TEMPORARY sqlite file (never committed). Stdlib only.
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

from trading_lab.data.registry.store import RegistryStore, SCHEMA_VERSION  # noqa: E402

EXPECTED_TABLES = {
    "schema_migrations",
    "source",
    "dataset_snapshot",
    "feature_set",
    "thesis",
    "hypothesis",
    "experiment",
    "backtest_run",
    "validation_result",
    "artifact",
    "decision",
}


class TestRegistrySchema(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.store = RegistryStore(os.path.join(self._tmp.name, "registry_test.sqlite"))

    def tearDown(self) -> None:
        self.store.close()
        self._tmp.cleanup()

    def _tables(self) -> set[str]:
        rows = self.store.connect().execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
        return {r["name"] for r in rows}

    def test_initialize_creates_all_tables(self) -> None:
        self.store.initialize_schema()
        self.assertEqual(EXPECTED_TABLES, self._tables() & EXPECTED_TABLES)
        self.assertTrue(EXPECTED_TABLES.issubset(self._tables()))

    def test_foreign_keys_on(self) -> None:
        self.store.initialize_schema()
        flag = self.store.connect().execute("PRAGMA foreign_keys").fetchone()[0]
        self.assertEqual(flag, 1)

    def test_initial_version_present(self) -> None:
        self.store.initialize_schema()
        row = self.store.connect().execute(
            "SELECT version FROM schema_migrations"
        ).fetchone()
        self.assertEqual(row["version"], SCHEMA_VERSION)

    def test_initialize_twice_is_idempotent(self) -> None:
        self.store.initialize_schema()
        self.store.initialize_schema()  # must not raise
        count = self.store.connect().execute(
            "SELECT COUNT(*) AS c FROM schema_migrations"
        ).fetchone()["c"]
        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
