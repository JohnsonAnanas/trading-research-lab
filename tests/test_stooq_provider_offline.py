"""Stooq provider parses the SYNTHETIC fixture offline and imports no network lib.

The fixture (tests/fixtures/stooq/spy_sample.csv) is synthetic, not downloaded.
"""
from __future__ import annotations

import ast
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.providers import stooq  # noqa: E402
from trading_lab.data.providers.stooq import parse_stooq_csv  # noqa: E402

FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "stooq", "spy_sample.csv")
NETWORK_MODULES = {
    "requests", "urllib", "urllib.request", "http", "http.client",
    "socket", "aiohttp", "httpx", "ssl",
}


class TestStooqProviderOffline(unittest.TestCase):
    def test_parses_fixture(self) -> None:
        rows = parse_stooq_csv(FIXTURE, ticker="spy")
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[0].date, "2024-01-02")
        self.assertAlmostEqual(rows[0].close, 472.10)

    def test_deterministic_instrument_id(self) -> None:
        rows = parse_stooq_csv(FIXTURE, ticker="spy")
        self.assertEqual(rows[0].instrument_id, "stooq:US:SPY")
        self.assertTrue(all(r.instrument_id == "stooq:US:SPY" for r in rows))

    def test_source_is_stooq(self) -> None:
        rows = parse_stooq_csv(FIXTURE, ticker="spy")
        self.assertTrue(all(r.source == "stooq" for r in rows))

    def test_known_at_and_ingest_time_present(self) -> None:
        rows = parse_stooq_csv(FIXTURE, ticker="spy")
        for r in rows:
            self.assertTrue(r.known_at)
            self.assertTrue(r.ingest_time)
            self.assertTrue(r.event_time)

    def test_no_network_imports_in_provider(self) -> None:
        # Static check: the provider module imports no network library.
        src = open(stooq.__file__, "r", encoding="utf-8").read()
        tree = ast.parse(src)
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    imported.add(node.module)
        self.assertEqual(imported & NETWORK_MODULES, set(),
                         msg=f"provider imports network modules: {imported & NETWORK_MODULES}")


if __name__ == "__main__":
    unittest.main()
