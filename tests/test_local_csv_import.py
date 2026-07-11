"""Local CSV import of manually-acquired Stooq data (Step 55). No network.

Uses the SYNTHETIC fixture (tests/fixtures/stooq/spy_sample.csv) copied into a
tempfile inbox. No permanent DB/data is written.
"""
from __future__ import annotations

import ast
import os
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data import inbox as inbox_mod  # noqa: E402
from trading_lab.data import local_import as li_mod  # noqa: E402
from trading_lab.data.local_import import (  # noqa: E402
    LocalCsvImportRequest,
    LocalImportError,
    import_local_stooq_csv,
)
from trading_lab.data.registry.store import RegistryStore  # noqa: E402
from trading_lab.data.source_policy import (  # noqa: E402
    SourceNotAllowedError,
    validate_source_for_ohlcv_ingestion,
)

FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "stooq", "spy_sample.csv")
NETWORK_MODULES = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}


class TestLocalCsvImport(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.inbox = os.path.join(self._tmp.name, "_inbox")
        os.makedirs(self.inbox)
        self.csv = os.path.join(self.inbox, "spy.us.csv")
        shutil.copy(FIXTURE, self.csv)
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _req(self, dry_run, csv_path=None):
        return LocalCsvImportRequest(
            source_id="stooq_ohlcv_mvp", provider="stooq", ticker="SPY",
            csv_path=csv_path or self.csv, lake_root=self.lake,
            registry_path=self.registry, dry_run=dry_run,
        )

    def test_dry_run_passes_and_writes_nothing(self) -> None:
        res = import_local_stooq_csv(self._req(dry_run=True), inbox_root=self.inbox)
        self.assertEqual(res.row_count, 8)
        self.assertFalse(res.written)
        self.assertFalse(os.path.exists(self.lake))
        self.assertFalse(os.path.exists(self.registry))
        self.assertTrue(res.snapshot_id.startswith("snap_stooq_"))

    def test_write_creates_lake_and_registry(self) -> None:
        res = import_local_stooq_csv(self._req(dry_run=False), inbox_root=self.inbox)
        self.assertTrue(res.written)
        self.assertTrue(os.path.exists(res.lake_path))
        self.assertTrue(os.path.abspath(res.lake_path).startswith(os.path.abspath(self.lake)))
        store = RegistryStore(self.registry)
        try:
            src = store.get_source("stooq_ohlcv_mvp")
            snap = store.get_dataset_snapshot(res.snapshot_id)
            self.assertIsNotNone(src)
            self.assertEqual(src.provider, "stooq")
            self.assertEqual(snap.asset_universe, "stooq:US:SPY")
        finally:
            store.close()

    def test_metadata_marks_manual_acquisition(self) -> None:
        res = import_local_stooq_csv(self._req(dry_run=False), inbox_root=self.inbox)
        store = RegistryStore(self.registry)
        try:
            meta = store.get_dataset_snapshot(res.snapshot_id).metadata
        finally:
            store.close()
        self.assertEqual(meta["acquisition_method"], "manual_browser_download")
        self.assertTrue(meta["stooq_programmatic_blocked"])
        self.assertEqual(meta["survivorship_free"], False)

    def test_path_outside_inbox_rejected(self) -> None:
        with self.assertRaises(LocalImportError):
            import_local_stooq_csv(self._req(dry_run=True, csv_path=FIXTURE), inbox_root=self.inbox)

    def test_path_traversal_rejected(self) -> None:
        traversal = os.path.join(self.inbox, "..", "spy.us.csv")
        with self.assertRaises(LocalImportError):
            import_local_stooq_csv(self._req(dry_run=True, csv_path=traversal), inbox_root=self.inbox)

    def test_warnings_present(self) -> None:
        res = import_local_stooq_csv(self._req(dry_run=True), inbox_root=self.inbox)
        joined = " ".join(res.warnings).lower()
        self.assertIn("survivorship", joined)
        self.assertIn("known_at", joined)


class TestStooqPolicyReclassification(unittest.TestCase):
    def test_stooq_primary_historical_ok(self) -> None:
        defn = validate_source_for_ohlcv_ingestion("stooq_ohlcv_mvp", usage="primary_historical")
        self.assertEqual(defn.provider, "stooq")

    def test_stooq_programmatic_fetch_refused(self) -> None:
        with self.assertRaises(SourceNotAllowedError):
            validate_source_for_ohlcv_ingestion("stooq_ohlcv_mvp", usage="programmatic_fetch")

    def test_tiingo_programmatic_fetch_ok(self) -> None:
        defn = validate_source_for_ohlcv_ingestion("tiingo_ohlcv_actions", usage="programmatic_fetch")
        self.assertEqual(defn.provider, "tiingo")

    def test_yahoo_refused_both_usages(self) -> None:
        for usage in ("primary_historical", "programmatic_fetch"):
            with self.assertRaises(SourceNotAllowedError):
                validate_source_for_ohlcv_ingestion("yahoo_crosscheck", usage=usage)

    def test_alpaca_refused_both_usages(self) -> None:
        from trading_lab.data.source_policy import SourcePolicyError
        for usage in ("primary_historical", "programmatic_fetch"):
            with self.assertRaises(SourcePolicyError):
                validate_source_for_ohlcv_ingestion("alpaca_execution_reference", usage=usage)


class TestNoNetworkImports(unittest.TestCase):
    def _top_imports(self, module):
        with open(module.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=module.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    names.add(node.module)
        return names

    def test_local_import_no_network(self) -> None:
        self.assertEqual(self._top_imports(li_mod) & NETWORK_MODULES, set())

    def test_inbox_no_network(self) -> None:
        self.assertEqual(self._top_imports(inbox_mod) & NETWORK_MODULES, set())


if __name__ == "__main__":
    unittest.main()
