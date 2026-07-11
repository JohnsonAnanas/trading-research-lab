"""Tiingo fetch executor (Step 57): guards + monkeypatched success. No real network."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.fetch_plan import FetchPlan, FetchRequest  # noqa: E402
from trading_lab.data.providers import tiingo_fetcher  # noqa: E402
from trading_lab.data.providers.tiingo_fetch_plan import build_first_tiingo_fetch_plan  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402
from trading_lab.data.tiingo_fetch_executor import (  # noqa: E402
    TiingoFetchError,
    execute_tiingo_fetch_plan,
)

FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "tiingo", "spy_sample.json")
FAKE_TOKEN = "FAKE_TEST_TOKEN_DO_NOT_LOG"
with open(FIXTURE, encoding="utf-8") as _fh:
    FIXTURE_TEXT = _fh.read()


def _wrong_plan():
    req = FetchRequest(
        request_id="r", provider="stooq", source_id="stooq_ohlcv_mvp",
        dataset_name="ohlcv_daily_raw", instruments=("SPY",),
        start_date="2020-01-01", end_date="2026-06-09",
        known_at_policy="fetch_time_as_known_at_mvp_non_pit",
    )
    return FetchPlan(plan_id="p", requests=[req], requires_explicit_go=True,
                     target_lake_root="data/lake", target_registry_path="data/registry.sqlite")


class TestTiingoExecutorGuards(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")
        self.plan = build_first_tiingo_fetch_plan()
        self._saved = os.environ.pop("TIINGO_API_TOKEN", None)

    def tearDown(self) -> None:
        if self._saved is not None:
            os.environ["TIINGO_API_TOKEN"] = self._saved
        self._tmp.cleanup()

    def _none_created(self) -> None:
        self.assertFalse(os.path.exists(self.lake))
        self.assertFalse(os.path.exists(self.registry))

    def test_without_go_fails(self) -> None:
        with self.assertRaises(TiingoFetchError):
            execute_tiingo_fetch_plan(self.plan, self.lake, self.registry,
                                      allow_network=True, go=False, token=FAKE_TOKEN)
        self._none_created()

    def test_without_allow_network_fails(self) -> None:
        with self.assertRaises(TiingoFetchError):
            execute_tiingo_fetch_plan(self.plan, self.lake, self.registry,
                                      allow_network=False, go=True, token=FAKE_TOKEN)
        self._none_created()

    def test_missing_token_fails(self) -> None:
        from trading_lab.data.providers.tiingo_fetcher import TiingoTokenMissingError
        with self.assertRaises(TiingoTokenMissingError):
            execute_tiingo_fetch_plan(self.plan, self.lake, self.registry,
                                      allow_network=True, go=True, token=None)
        self._none_created()

    def test_wrong_provider_fails(self) -> None:
        with self.assertRaises(TiingoFetchError):
            execute_tiingo_fetch_plan(_wrong_plan(), self.lake, self.registry,
                                      allow_network=True, go=True, token=FAKE_TOKEN)
        self._none_created()


class TestTiingoExecutorSuccess(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")
        self.manifest = os.path.join(self._tmp.name, "manifest.json")
        self.plan = build_first_tiingo_fetch_plan()
        self._orig = tiingo_fetcher.fetch_tiingo_eod_json_text

    def tearDown(self) -> None:
        tiingo_fetcher.fetch_tiingo_eod_json_text = self._orig
        self._tmp.cleanup()

    def _patch(self, fn):
        tiingo_fetcher.fetch_tiingo_eod_json_text = fn

    def _run(self):
        return execute_tiingo_fetch_plan(
            self.plan, self.lake, self.registry, self.manifest,
            allow_network=True, go=True, token=FAKE_TOKEN,
        )

    def test_success_writes_8_jsonl(self) -> None:
        self._patch(lambda symbol, s, e, **kw: FIXTURE_TEXT)
        res = self._run()
        self.assertTrue(res.all_succeeded)
        self.assertEqual(len(res.instruments_succeeded), 8)
        self.assertEqual(len(res.lake_paths), 8)
        for p in res.lake_paths:
            self.assertTrue(os.path.exists(p))
            self.assertTrue(os.path.abspath(p).startswith(os.path.abspath(self.lake)))
            self.assertTrue(p.endswith("part.jsonl"))

    def test_registry_has_8_snapshots(self) -> None:
        self._patch(lambda symbol, s, e, **kw: FIXTURE_TEXT)
        res = self._run()
        store = RegistryStore(self.registry)
        try:
            n_src = store.connect().execute("SELECT COUNT(*) AS c FROM source").fetchone()["c"]
            n_snap = store.connect().execute("SELECT COUNT(*) AS c FROM dataset_snapshot").fetchone()["c"]
            snap = store.get_dataset_snapshot(res.dataset_snapshots[0])
        finally:
            store.close()
        self.assertEqual(n_src, 1)
        self.assertEqual(n_snap, 8)
        self.assertEqual(snap.source_id, "tiingo_ohlcv_actions")

    def test_actions_companion_and_metadata(self) -> None:
        self._patch(lambda symbol, s, e, **kw: FIXTURE_TEXT)
        res = self._run()
        for p in res.lake_paths:
            actions = p.replace("part.jsonl", "actions.jsonl")
            self.assertTrue(os.path.exists(actions))
        store = RegistryStore(self.registry)
        try:
            meta = store.get_dataset_snapshot(res.dataset_snapshots[0]).metadata
        finally:
            store.close()
        self.assertIn("action_count", meta)
        self.assertEqual(meta["corporate_action_count"], 2)  # two divCash rows in fixture

    def test_manifest_has_no_token(self) -> None:
        self._patch(lambda symbol, s, e, **kw: FIXTURE_TEXT)
        self._run()
        with open(self.manifest, encoding="utf-8") as fh:
            raw = fh.read()
        self.assertNotIn(FAKE_TOKEN, raw)
        man = json.loads(raw)
        self.assertFalse(man["token_present_in_manifest"])
        self.assertFalse(man["is_trade_signal"])
        self.assertEqual(len(man["instruments"]), 8)
        for entry in man["instruments"]:
            self.assertNotIn("rows", entry)

    def test_partial_failure(self) -> None:
        def flaky(symbol, s, e, **kw):
            if symbol == "DBC":
                raise tiingo_fetcher.TiingoFetchError("DBC: simulated")
            return FIXTURE_TEXT
        self._patch(flaky)
        res = self._run()
        self.assertFalse(res.all_succeeded)
        self.assertIn("DBC", res.instruments_failed)
        self.assertEqual(len(res.instruments_succeeded), 7)

    def test_content_hash_deterministic(self) -> None:
        self._patch(lambda symbol, s, e, **kw: FIXTURE_TEXT)
        res1 = self._run()
        tmp2 = tempfile.TemporaryDirectory()
        try:
            res2 = execute_tiingo_fetch_plan(
                self.plan, os.path.join(tmp2.name, "lake"),
                os.path.join(tmp2.name, "registry.sqlite"),
                allow_network=True, go=True, token=FAKE_TOKEN,
            )
        finally:
            tmp2.cleanup()
        # same fixture -> identical content hash for the same symbol (SPY first)
        self.assertEqual(res1.dataset_snapshots[0], res2.dataset_snapshots[0])

    def test_token_was_logged_flag_false(self) -> None:
        self._patch(lambda symbol, s, e, **kw: FIXTURE_TEXT)
        self.assertFalse(self._run().token_was_logged)

    def test_no_db_committed_in_repo(self) -> None:
        self._patch(lambda symbol, s, e, **kw: FIXTURE_TEXT)
        self._run()
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "registry.sqlite")))


if __name__ == "__main__":
    unittest.main()
