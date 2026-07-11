"""Stooq fetcher network guard (Step 54): no-network by default, no import-time net."""
from __future__ import annotations

import ast
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.providers import stooq_fetcher as SF  # noqa: E402
from trading_lab.data.providers.stooq_fetcher import (  # noqa: E402
    FetchExecutionError,
    NetworkNotAllowedError,
    fetch_stooq_csv_text,
    parse_fetched_stooq_csv_text,
    stooq_url_for_symbol,
)

NETWORK_MODULES = {
    "requests", "urllib", "urllib.request", "http", "http.client",
    "socket", "aiohttp", "httpx", "ssl",
}

SAMPLE_CSV = (
    "Date,Open,High,Low,Close,Volume\n"
    "2020-01-02,100.0,101.5,99.5,101.0,1000000\n"
    "2020-01-03,101.0,102.0,100.5,101.8,1100000\n"
)


class TestStooqFetcherGuard(unittest.TestCase):
    def test_no_network_by_default_raises(self) -> None:
        with self.assertRaises(NetworkNotAllowedError):
            fetch_stooq_csv_text("SPY")
        with self.assertRaises(NetworkNotAllowedError):
            fetch_stooq_csv_text("SPY", allow_network=False)

    def test_module_top_level_imports_no_network(self) -> None:
        with open(SF.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=SF.__file__)
        top_imports: set = set()
        for node in tree.body:  # TOP-LEVEL only (function-local imports allowed)
            if isinstance(node, ast.Import):
                top_imports.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    top_imports.add(node.module)
        self.assertEqual(top_imports & NETWORK_MODULES, set(),
                         msg=f"top-level network import: {top_imports & NETWORK_MODULES}")

    def test_network_lib_only_inside_guarded_function(self) -> None:
        # urllib must appear ONLY inside fetch_stooq_csv_text.
        with open(SF.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=SF.__file__)
        guarded = [n for n in tree.body
                   if isinstance(n, ast.FunctionDef) and n.name == "fetch_stooq_csv_text"]
        self.assertEqual(len(guarded), 1)
        found_in_guard = any(
            isinstance(n, ast.Import) and any(a.name.startswith("urllib") for a in n.names)
            for n in ast.walk(guarded[0])
        )
        self.assertTrue(found_in_guard, "urllib import not found inside the guarded function")

    def test_url_normalization(self) -> None:
        self.assertEqual(stooq_url_for_symbol("SPY"), "https://stooq.com/q/d/l/?s=spy.us&i=d")
        self.assertTrue(stooq_url_for_symbol("qqq.us").endswith("s=qqq.us&i=d"))

    def test_parse_fetched_validates_rows(self) -> None:
        rows = parse_fetched_stooq_csv_text(
            SAMPLE_CSV, ticker="SPY",
            known_at="2020-01-03T22:00:00+00:00", ingest_time="2020-01-03T22:00:00+00:00",
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0].instrument_id, "stooq:US:SPY")
        self.assertTrue(all(r.source == "stooq" for r in rows))

    def test_parse_empty_raises(self) -> None:
        with self.assertRaises(FetchExecutionError):
            parse_fetched_stooq_csv_text(
                "Date,Open,High,Low,Close,Volume\n", ticker="SPY",
                known_at="2020-01-03T22:00:00+00:00", ingest_time="2020-01-03T22:00:00+00:00",
            )


if __name__ == "__main__":
    unittest.main()
