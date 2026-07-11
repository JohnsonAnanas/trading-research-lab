"""Tiingo EOD parser offline (Step 56). Synthetic fixture, no network."""
from __future__ import annotations

import ast
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.contracts import validate_ohlcv_bar  # noqa: E402
from trading_lab.data.providers import tiingo_parser as TP  # noqa: E402

FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "tiingo", "spy_sample.json")
NETWORK_MODULES = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}
KNOWN_AT = "2026-06-09T00:00:00+00:00"


class TestTiingoParserOffline(unittest.TestCase):
    def setUp(self) -> None:
        with open(FIXTURE, encoding="utf-8") as fh:
            self.text = fh.read()

    def test_parses_rows(self) -> None:
        rows = TP.parse_tiingo_eod_json_text(self.text, "SPY", KNOWN_AT, KNOWN_AT)
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0].date, "2020-01-02")
        self.assertEqual(rows[0].instrument_id, "tiingo:US:SPY")
        self.assertTrue(all(r.source == "tiingo" for r in rows))

    def test_rows_validate(self) -> None:
        rows = TP.parse_tiingo_eod_json_text(self.text, "SPY", KNOWN_AT, KNOWN_AT)
        for r in rows:
            validate_ohlcv_bar(r)  # must not raise

    def test_actions_preserved(self) -> None:
        actions = TP.parse_tiingo_eod_actions(self.text)
        self.assertEqual(len(actions), 5)
        by_date = {a["date"]: a for a in actions}
        self.assertAlmostEqual(by_date["2020-03-20"]["divCash"], 1.406)
        self.assertEqual(by_date["2020-01-02"]["splitFactor"], 1.0)
        self.assertIn("adjClose", by_date["2020-01-02"])

    def test_content_hash_present(self) -> None:
        rows = TP.parse_tiingo_eod_json_text(self.text, "SPY", KNOWN_AT, KNOWN_AT)
        self.assertTrue(all(r.content_hash for r in rows))

    def test_module_imports_no_network(self) -> None:
        with open(TP.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=TP.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    names.add(node.module)
        self.assertEqual(names & NETWORK_MODULES, set())

    def test_no_token_handling(self) -> None:
        # parser source must not reference a token env var.
        with open(TP.__file__, encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn("TIINGO_API_TOKEN", src)
        self.assertNotIn("os.environ", src)


if __name__ == "__main__":
    unittest.main()
