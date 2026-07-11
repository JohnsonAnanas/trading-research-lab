"""CBOE volatility fetcher guards + offline parser (Step 67). No real network."""
from __future__ import annotations

import ast
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.providers import cboe_fetcher as CBOE  # noqa: E402

NETWORK = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}
FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "cboe", "vix_history_sample.csv")


class TestCboeFetcherGuard(unittest.TestCase):
    def test_no_network_by_default(self) -> None:
        with self.assertRaises(CBOE.VolNetworkNotAllowedError):
            CBOE.fetch_csv_text("https://cdn.cboe.com/x.csv")
        with self.assertRaises(CBOE.VolNetworkNotAllowedError):
            CBOE.fetch_csv_text("https://cdn.cboe.com/x.csv", allow_network=False)

    def test_parse_cboe_csv(self) -> None:
        with open(FIXTURE, encoding="utf-8") as fh:
            text = fh.read()
        obs = CBOE.parse_cboe_vix_csv_text(text, "VIX", "cboe_close_known_at_eod_mvp_non_pit",
                                           known_at="2026-06-09T00:00:00+00:00")
        self.assertEqual(len(obs), 5)
        self.assertEqual(obs[0].date, "2020-01-02")
        self.assertEqual(obs[0].value, 12.47)  # CLOSE column
        self.assertEqual(obs[0].provider, "cboe")

    def test_parse_rejects_html(self) -> None:
        with self.assertRaises(CBOE.VolParseError):
            CBOE.parse_cboe_vix_csv_text("<!DOCTYPE html><html>...", "VIX", "p")

    def test_url_builder(self) -> None:
        self.assertIn("cboe.com", CBOE.cboe_history_url("VIX"))
        self.assertIn("VIX3M", CBOE.cboe_history_url("VIX3M"))

    def test_top_level_no_network_imports(self) -> None:
        with open(CBOE.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=CBOE.__file__)
        top = set()
        for node in tree.body:
            if isinstance(node, ast.Import):
                top.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    top.add(node.module)
        self.assertEqual(top & NETWORK, set())


if __name__ == "__main__":
    unittest.main()
