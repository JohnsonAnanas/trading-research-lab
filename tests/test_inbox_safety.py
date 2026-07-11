"""Inbox path-safety helpers (Step 55). No network, no data."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.inbox import (  # noqa: E402
    default_inbox_path,
    is_path_under,
    list_inbox_csvs,
    ticker_from_filename,
)
from trading_lab.data.local_import import LocalImportError, validate_inbox_path  # noqa: E402


class TestInboxSafety(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.inbox = os.path.join(self._tmp.name, "_inbox")
        os.makedirs(self.inbox)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_default_inbox_path(self) -> None:
        self.assertEqual(default_inbox_path(), os.path.join("data", "lake", "_inbox"))

    def test_is_path_under_true(self) -> None:
        child = os.path.join(self.inbox, "spy.us.csv")
        self.assertTrue(is_path_under(self.inbox, child))

    def test_is_path_under_false_outside(self) -> None:
        self.assertFalse(is_path_under(self.inbox, os.path.join(self._tmp.name, "evil.csv")))

    def test_is_path_under_false_traversal(self) -> None:
        traversal = os.path.join(self.inbox, "..", "..", "etc", "passwd")
        self.assertFalse(is_path_under(self.inbox, traversal))

    def test_list_inbox_csvs(self) -> None:
        for name in ("spy.us.csv", "qqq.us.csv", "notes.txt"):
            with open(os.path.join(self.inbox, name), "w", encoding="utf-8") as fh:
                fh.write("x")
        found = [os.path.basename(p) for p in list_inbox_csvs(self.inbox)]
        self.assertEqual(found, ["qqq.us.csv", "spy.us.csv"])

    def test_list_inbox_csvs_missing_dir(self) -> None:
        self.assertEqual(list_inbox_csvs(os.path.join(self._tmp.name, "nope")), [])

    def test_ticker_from_filename(self) -> None:
        self.assertEqual(ticker_from_filename("/x/spy.us.csv"), "SPY")
        self.assertEqual(ticker_from_filename("qqq.csv"), "QQQ")

    def test_validate_inbox_path_rejects_outside(self) -> None:
        with self.assertRaises(LocalImportError):
            validate_inbox_path(os.path.join(self._tmp.name, "evil.csv"), self.inbox)

    def test_validate_inbox_path_rejects_traversal(self) -> None:
        with self.assertRaises(LocalImportError):
            validate_inbox_path(os.path.join(self.inbox, "..", "evil.csv"), self.inbox)

    def test_validate_inbox_path_rejects_missing_file(self) -> None:
        with self.assertRaises(LocalImportError):
            validate_inbox_path(os.path.join(self.inbox, "absent.csv"), self.inbox)


if __name__ == "__main__":
    unittest.main()
