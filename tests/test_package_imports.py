"""Every trading_lab package must import cleanly — no network, no heavy deps.

Run with: ``python -m unittest discover -s tests`` (stdlib only).
"""
from __future__ import annotations

import importlib
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

PACKAGES = [
    "trading_lab",
    "trading_lab.knowledge",
    "trading_lab.data",
    "trading_lab.features",
    "trading_lab.research",
    "trading_lab.validation",
    "trading_lab.portfolio",
    "trading_lab.reporting",
    "trading_lab.execution_quarantine",
]


class TestPackageImports(unittest.TestCase):
    def test_all_packages_import(self) -> None:
        for name in PACKAGES:
            with self.subTest(package=name):
                importlib.import_module(name)

    def test_execution_is_disabled(self) -> None:
        from trading_lab.execution_quarantine import disabled

        self.assertFalse(disabled.is_execution_enabled())
        self.assertFalse(disabled.EXECUTION_ENABLED)
        self.assertEqual(disabled.EXECUTION_STATUS, "DISABLED")
        # The tripwire must not raise while execution is disabled.
        disabled.assert_execution_disabled()


if __name__ == "__main__":
    unittest.main()
