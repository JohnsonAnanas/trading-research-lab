"""Fetch executor guards + monkeypatched success (Step 54). No real network."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data import fetch_executor  # noqa: E402
from trading_lab.data.fetch_executor import (  # noqa: E402
    FetchExecutionError,
    execute_fetch_plan,
)
from trading_lab.data.fetch_plan import FetchPlan, FetchRequest  # noqa: E402
from trading_lab.data.providers import stooq_fetcher  # noqa: E402
from trading_lab.data.providers.stooq_fetch_plan import build_first_stooq_fetch_plan  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402

ALL8 = ("SPY", "QQQ", "GLD", "SHY", "TLT", "DBC", "RSP", "HYG")


def _fake_csv(symbol: str) -> str:
    return (
        "Date,Open,High,Low,Close,Volume\n"
        "2019-12-31,90.0,91.0,89.0,90.5,900000\n"  # before range -> filtered out
        "2020-01-02,100.0,101.0,99.0,100.5,1000000\n"
        "2020-01-03,100.5,102.0,100.0,101.5,1100000\n"
        "2026-06-08,200.0,201.0,199.0,200.5,1200000\n"
    )


def _stooq_request(provider="stooq", source_id="stooq_ohlcv_mvp", instruments=ALL8):
    return FetchRequest(
        request_id="r1", provider=provider, source_id=source_id,
        dataset_name="ohlcv_daily_raw", instruments=tuple(instruments),
        start_date="2020-01-01", end_date="2026-06-09",
        known_at_policy="fetch_time_as_known_at_mvp_non_pit",
    )


def _plan(request=None, requires_explicit_go=True):
    return FetchPlan(
        plan_id="plan_test", requests=[request or _stooq_request()],
        requires_explicit_go=requires_explicit_go, network_allowed=False,
        target_lake_root="data/lake", target_registry_path="data/registry.sqlite",
    )


class TestExecutorGuards(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_without_go_fails_before_network(self) -> None:
        with self.assertRaises(FetchExecutionError):
            execute_fetch_plan(_plan(), self.lake, self.registry, allow_network=True, go=False)
        self.assertFalseExists()

    def test_without_allow_network_fails(self) -> None:
        with self.assertRaises(FetchExecutionError):
            execute_fetch_plan(_plan(), self.lake, self.registry, allow_network=False, go=True)
        self.assertFalseExists()

    def test_requires_explicit_go_plan_flag(self) -> None:
        with self.assertRaises(FetchExecutionError):
            execute_fetch_plan(_plan(requires_explicit_go=False), self.lake, self.registry,
                               allow_network=True, go=True)

    def test_unsupported_provider_fails(self) -> None:
        req = _stooq_request(provider="norgate", source_id="norgate_survivorship_free")
        with self.assertRaises(FetchExecutionError):
            execute_fetch_plan(_plan(req), self.lake, self.registry, allow_network=True, go=True)
        self.assertFalseExists()

    def test_yahoo_source_rejected(self) -> None:
        req = _stooq_request(provider="yahoo", source_id="yahoo_crosscheck")
        with self.assertRaises(FetchExecutionError):
            execute_fetch_plan(_plan(req), self.lake, self.registry, allow_network=True, go=True)

    def test_alpaca_source_rejected(self) -> None:
        req = _stooq_request(provider="alpaca", source_id="alpaca_execution_reference")
        with self.assertRaises(FetchExecutionError):
            execute_fetch_plan(_plan(req), self.lake, self.registry, allow_network=True, go=True)

    def assertFalseExists(self) -> None:
        self.assertFalse(os.path.exists(self.lake))
        self.assertFalse(os.path.exists(self.registry))


class TestExecutorSuccessMocked(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")
        self.manifest = os.path.join(self._tmp.name, "manifest.json")
        self._orig = stooq_fetcher.fetch_stooq_csv_text

    def tearDown(self) -> None:
        stooq_fetcher.fetch_stooq_csv_text = self._orig
        self._tmp.cleanup()

    def _patch(self, fn) -> None:
        stooq_fetcher.fetch_stooq_csv_text = fn

    def test_full_success_writes_everything(self) -> None:
        self._patch(lambda symbol, **kw: _fake_csv(symbol))
        res = execute_fetch_plan(
            build_first_stooq_fetch_plan(), self.lake, self.registry,
            allow_network=True, go=True, manifest_path=self.manifest,
        )
        self.assertTrue(res.all_succeeded)
        self.assertEqual(len(res.instruments_succeeded), 8)
        self.assertEqual(len(res.lake_paths), 8)
        for p in res.lake_paths:
            self.assertTrue(os.path.exists(p))
            self.assertTrue(os.path.abspath(p).startswith(os.path.abspath(self.lake)))
        self.assertTrue(os.path.exists(self.manifest))

    def test_registry_has_source_and_8_snapshots(self) -> None:
        self._patch(lambda symbol, **kw: _fake_csv(symbol))
        execute_fetch_plan(build_first_stooq_fetch_plan(), self.lake, self.registry,
                           allow_network=True, go=True, manifest_path=self.manifest)
        store = RegistryStore(self.registry)
        try:
            n_src = store.connect().execute("SELECT COUNT(*) AS c FROM source").fetchone()["c"]
            n_snap = store.connect().execute(
                "SELECT COUNT(*) AS c FROM dataset_snapshot").fetchone()["c"]
        finally:
            store.close()
        self.assertEqual(n_src, 1)
        self.assertEqual(n_snap, 8)

    def test_manifest_contains_8_instruments_no_raw_rows(self) -> None:
        import json
        self._patch(lambda symbol, **kw: _fake_csv(symbol))
        execute_fetch_plan(build_first_stooq_fetch_plan(), self.lake, self.registry,
                           allow_network=True, go=True, manifest_path=self.manifest)
        with open(self.manifest, encoding="utf-8") as fh:
            man = json.load(fh)
        self.assertEqual(len(man["instruments_succeeded"]), 8)
        self.assertEqual(len(man["instruments"]), 8)
        self.assertFalse(man["is_trade_signal"])
        # metadata only: no 'open'/'close'/'rows' raw payload
        for entry in man["instruments"]:
            self.assertNotIn("rows", entry)
            self.assertNotIn("open", entry)

    def test_dates_filtered_to_range(self) -> None:
        self._patch(lambda symbol, **kw: _fake_csv(symbol))
        execute_fetch_plan(build_first_stooq_fetch_plan(), self.lake, self.registry,
                           allow_network=True, go=True, manifest_path=self.manifest)
        store = RegistryStore(self.registry)
        try:
            row = store.connect().execute(
                "SELECT start_date, end_date FROM dataset_snapshot LIMIT 1").fetchone()
        finally:
            store.close()
        self.assertEqual(row["start_date"], "2020-01-02")
        self.assertEqual(row["end_date"], "2026-06-08")  # 2027 row filtered out

    def test_partial_failure_records_and_not_all_success(self) -> None:
        def flaky(symbol, **kw):
            if symbol == "DBC":
                raise stooq_fetcher.FetchExecutionError("DBC: simulated failure")
            return _fake_csv(symbol)
        self._patch(flaky)
        res = execute_fetch_plan(build_first_stooq_fetch_plan(), self.lake, self.registry,
                                 allow_network=True, go=True, manifest_path=self.manifest)
        self.assertFalse(res.all_succeeded)
        self.assertIn("DBC", res.instruments_failed)
        self.assertEqual(len(res.instruments_succeeded), 7)


if __name__ == "__main__":
    unittest.main()
