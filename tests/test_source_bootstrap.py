"""Bootstrap static sources into a temporary registry. No data, no permanent DB.
"""
from __future__ import annotations

import dataclasses
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.source_bootstrap import bootstrap_sources  # noqa: E402
from trading_lab.data.sources import all_source_definitions, get_source_definition  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402

MARKET_DATA_TOKENS = ("ohlcv", "bars", "price", "quote", "tick", "candle", "instrument")


class TestSourceBootstrap(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")
        self.store = RegistryStore(self.registry)

    def tearDown(self) -> None:
        self.store.close()
        self._tmp.cleanup()

    def _count_sources(self) -> int:
        return self.store.connect().execute(
            "SELECT COUNT(*) AS c FROM source"
        ).fetchone()["c"]

    def test_bootstrap_inserts_all(self) -> None:
        res = bootstrap_sources(self.store)
        n = len(all_source_definitions())
        self.assertEqual(res.attempted, n)
        self.assertEqual(res.inserted_or_updated, n)
        self.assertEqual(self._count_sources(), n)

    def test_bootstrap_idempotent(self) -> None:
        bootstrap_sources(self.store)
        first = self._count_sources()
        bootstrap_sources(self.store)
        self.assertEqual(self._count_sources(), first)

    def test_get_source_finds_stooq(self) -> None:
        bootstrap_sources(self.store)
        rec = self.store.get_source("stooq_ohlcv_mvp")
        self.assertIsNotNone(rec)
        self.assertEqual(rec.provider, "stooq")

    def test_notes_contain_survivorship_and_risk(self) -> None:
        bootstrap_sources(self.store)
        rec = self.store.get_source("stooq_ohlcv_mvp")
        self.assertIn("survivorship", rec.notes.lower())
        self.assertIn("risk", rec.notes.lower())

    def test_no_market_data_tables(self) -> None:
        bootstrap_sources(self.store)
        rows = self.store.connect().execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        names = {r["name"].lower() for r in rows}
        for name in names:
            for token in MARKET_DATA_TOKENS:
                self.assertNotIn(token, name, msg=f"unexpected market-data table: {name}")

    def test_no_permanent_db_in_repo(self) -> None:
        bootstrap_sources(self.store)
        # The only DB lives under the tempdir; nothing leaks into the repo root.
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "registry.sqlite")))
        self.assertTrue(os.path.exists(self.registry))  # the explicit tempfile

    def test_bootstrap_subset(self) -> None:
        one = get_source_definition("alfred_macro_vintage")
        res = bootstrap_sources(self.store, sources=(one,))
        self.assertEqual(res.attempted, 1)
        self.assertEqual(self._count_sources(), 1)

    def test_bootstrap_invalid_source_raises(self) -> None:
        valid = get_source_definition("stooq_ohlcv_mvp")
        bad = dataclasses.replace(valid, source_id="", status="rejected_primary")
        with self.assertRaises(ValueError):
            bootstrap_sources(self.store, sources=(bad,))


if __name__ == "__main__":
    unittest.main()
