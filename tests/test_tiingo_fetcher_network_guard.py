"""Tiingo fetcher guards (Step 57): no-network default, token never leaked."""
from __future__ import annotations

import ast
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.providers import tiingo_fetcher as TF  # noqa: E402
from trading_lab.data.providers.tiingo_fetcher import (  # noqa: E402
    NetworkNotAllowedError,
    TiingoTokenMissingError,
    fetch_tiingo_eod_json_text,
    get_tiingo_token,
    sanitize_error_message,
)

NETWORK_MODULES = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}
FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "tiingo", "spy_sample.json")


class _FakeResp:
    def __init__(self, text, status=200):
        self._text = text
        self.status = status

    def getcode(self):
        return self.status

    def read(self):
        return self._text.encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class TestTiingoFetcherGuard(unittest.TestCase):
    def setUp(self) -> None:
        self._saved = os.environ.pop("TIINGO_API_TOKEN", None)

    def tearDown(self) -> None:
        if self._saved is not None:
            os.environ["TIINGO_API_TOKEN"] = self._saved

    def test_no_network_raises_before_token(self) -> None:
        # token absent; must still raise NetworkNotAllowedError (not token error).
        with self.assertRaises(NetworkNotAllowedError):
            fetch_tiingo_eod_json_text("SPY", "2020-01-01", "2026-06-09")

    def test_missing_token_raises_when_network_allowed(self) -> None:
        with self.assertRaises(TiingoTokenMissingError):
            fetch_tiingo_eod_json_text("SPY", "2020-01-01", "2026-06-09", allow_network=True)

    def test_get_token_raises_when_absent(self) -> None:
        with self.assertRaises(TiingoTokenMissingError):
            get_tiingo_token()

    def test_get_token_reads_env(self) -> None:
        os.environ["TIINGO_API_TOKEN"] = "SECRET_TEST_VALUE"
        try:
            self.assertEqual(get_tiingo_token(), "SECRET_TEST_VALUE")
        finally:
            os.environ.pop("TIINGO_API_TOKEN", None)

    def test_sanitize_removes_token(self) -> None:
        msg = sanitize_error_message("boom token=SECRET123 and Token SECRETABCDEFGH", "SECRET123")
        self.assertNotIn("SECRET123", msg)
        self.assertNotIn("SECRETABCDEFGH", msg)
        self.assertIn("REDACTED", msg)

    def test_module_top_level_no_network(self) -> None:
        with open(TF.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=TF.__file__)
        top = set()
        for node in tree.body:
            if isinstance(node, ast.Import):
                top.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    top.add(node.module)
        self.assertEqual(top & NETWORK_MODULES, set())

    def test_urllib_only_inside_guarded_function(self) -> None:
        with open(TF.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=TF.__file__)
        guarded = [n for n in tree.body
                   if isinstance(n, ast.FunctionDef) and n.name == "fetch_tiingo_eod_json_text"]
        self.assertEqual(len(guarded), 1)
        found = any(isinstance(n, ast.Import) and any(a.name.startswith("urllib") for a in n.names)
                    for n in ast.walk(guarded[0]))
        self.assertTrue(found)

    def test_mocked_successful_fetch_returns_json(self) -> None:
        import urllib.request
        with open(FIXTURE, encoding="utf-8") as fh:
            payload = fh.read()
        saved = urllib.request.urlopen
        urllib.request.urlopen = lambda req, timeout=None: _FakeResp(payload)
        try:
            text = fetch_tiingo_eod_json_text(
                "SPY", "2020-01-01", "2026-06-09", allow_network=True, token="FAKE_TOKEN"
            )
        finally:
            urllib.request.urlopen = saved
        self.assertTrue(text.lstrip().startswith("["))


if __name__ == "__main__":
    unittest.main()
