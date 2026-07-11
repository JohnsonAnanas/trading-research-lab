"""Macro fetch executor (Step 64): guards + mocked success. No real network."""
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

from trading_lab.data.macro_fetch_executor import MacroExecError, execute_macro_fetch_plan  # noqa: E402
from trading_lab.data.macro_fetch_plan import MacroFetchPlan, MacroSeriesRequest  # noqa: E402
from trading_lab.data.providers import fred_alfred_fetcher as FAF  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402

with open(os.path.join(REPO_ROOT, "tests", "fixtures", "fred", "dgs10_sample.csv"), encoding="utf-8") as _f:
    FRED_TEXT = _f.read()
with open(os.path.join(REPO_ROOT, "tests", "fixtures", "alfred", "walcl_vintage_sample.json"), encoding="utf-8") as _f:
    ALFRED_TEXT = _f.read()


def _fred_req():
    return MacroSeriesRequest(
        request_id="req_fred_dgs10", provider="fred", source_id="fred_macro_latest",
        series_id="DGS10", feature_ids=("dgs10_level",), start_date="2020-01-01",
        end_date="2026-06-09", vintage_required=False, known_at_policy="fred_latest",
        caveats=("quasi-final",), metadata={"vintage_false_justification": "near-final"})


def _alfred_req():
    return MacroSeriesRequest(
        request_id="req_alfred_walcl", provider="alfred", source_id="alfred_macro_vintage",
        series_id="WALCL", feature_ids=("net_liquidity_walcl_rrp_tga",), start_date="2020-01-01",
        end_date="2026-06-09", vintage_required=True, point_in_time_support=True,
        revision_sensitive=True, known_at_policy="alfred_vintage", caveats=("vintage",))


def _cboe_req():
    return MacroSeriesRequest(
        request_id="req_cboe_vix", provider="cboe", source_id="cboe_vix_reference",
        series_id="VIX", feature_ids=("vix_level",), start_date="2020-01-01",
        end_date="2026-06-09", known_at_policy="cboe", caveats=("access uncertain",))


def _plan(requests):
    return MacroFetchPlan(plan_id="plan_macro_test", requests=requests, requires_explicit_go=True,
                          network_allowed=False, target_lake_root="data/lake",
                          target_registry_path="data/registry.sqlite")


def _fake_fetch(url, allow_network=False, timeout_seconds=30):
    if "fredgraph" in url:
        return FRED_TEXT
    if "api.stlouisfed.org" in url:
        return ALFRED_TEXT
    raise FAF.MacroFetchError(f"unexpected url: {url}")


class TestExecutorGuards(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _none(self):
        self.assertFalse(os.path.exists(self.lake))
        self.assertFalse(os.path.exists(self.registry))

    def test_without_go_fails(self) -> None:
        with self.assertRaises(MacroExecError):
            execute_macro_fetch_plan(_plan([_fred_req()]), self.lake, self.registry,
                                     allow_network=True, go=False)
        self._none()

    def test_without_allow_network_fails(self) -> None:
        with self.assertRaises(MacroExecError):
            execute_macro_fetch_plan(_plan([_fred_req()]), self.lake, self.registry,
                                     allow_network=False, go=True)
        self._none()


class TestExecutorSuccess(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")
        self.manifest = os.path.join(self._tmp.name, "manifest.json")
        self._orig = FAF.fetch_csv_text
        FAF.fetch_csv_text = _fake_fetch
        self._saved_key = os.environ.pop("FRED_API_KEY", None)

    def tearDown(self) -> None:
        FAF.fetch_csv_text = self._orig
        if self._saved_key is not None:
            os.environ["FRED_API_KEY"] = self._saved_key
        self._tmp.cleanup()

    def _run(self, plan):
        return execute_macro_fetch_plan(plan, self.lake, self.registry, self.manifest,
                                        allow_network=True, go=True)

    def test_fred_and_alfred_success_with_key(self) -> None:
        os.environ["FRED_API_KEY"] = "TEST_KEY_DO_NOT_LOG"
        try:
            res = self._run(_plan([_fred_req(), _alfred_req(), _cboe_req()]))
        finally:
            os.environ.pop("FRED_API_KEY", None)
        self.assertTrue(res.all_succeeded)
        self.assertEqual(set(res.requests_succeeded), {"DGS10", "WALCL"})
        self.assertEqual(res.requests_skipped, ["VIX"])
        for p in res.lake_paths:
            self.assertTrue(os.path.exists(p))

    def test_registry_has_snapshots(self) -> None:
        os.environ["FRED_API_KEY"] = "TEST_KEY"
        try:
            self._run(_plan([_fred_req(), _alfred_req()]))
        finally:
            os.environ.pop("FRED_API_KEY", None)
        store = RegistryStore(self.registry)
        try:
            n = store.connect().execute("SELECT COUNT(*) AS c FROM dataset_snapshot").fetchone()["c"]
        finally:
            store.close()
        self.assertEqual(n, 2)

    def test_cboe_skipped_planned_not_executed(self) -> None:
        res = self._run(_plan([_fred_req(), _cboe_req()]))
        self.assertIn("VIX", res.requests_skipped)
        with open(self.manifest, encoding="utf-8") as fh:
            man = json.load(fh)
        vix = [s for s in man["series"] if s["series_id"] == "VIX"][0]
        self.assertEqual(vix["status"], "planned_not_executed")

    def test_alfred_no_key_no_fallback(self) -> None:
        # no FRED_API_KEY -> WALCL fails, NOT downgraded to FRED latest
        res = self._run(_plan([_fred_req(), _alfred_req()]))
        self.assertIn("WALCL", res.requests_failed)
        self.assertIn("DGS10", res.requests_succeeded)
        self.assertFalse(res.all_succeeded)
        err = " ".join(res.errors)
        self.assertIn("FRED_API_KEY", err)
        self.assertIn("NO fallback", err)
        # ensure no WALCL lake file written under any provider
        self.assertTrue(all("WALCL" not in p for p in res.lake_paths))

    def test_partial_failure_recorded(self) -> None:
        def flaky(url, allow_network=False, timeout_seconds=30):
            if "DGS2" in url:
                raise FAF.MacroFetchError("DGS2: simulated")
            return FRED_TEXT
        FAF.fetch_csv_text = flaky
        dgs2 = MacroSeriesRequest(request_id="r", provider="fred", source_id="fred_macro_latest",
                                  series_id="DGS2", feature_ids=("dgs2_level",),
                                  start_date="2020-01-01", end_date="2026-06-09",
                                  known_at_policy="fred_latest",
                                  metadata={"vintage_false_justification": "x"})
        res = self._run(_plan([_fred_req(), dgs2]))
        self.assertIn("DGS10", res.requests_succeeded)
        self.assertIn("DGS2", res.requests_failed)
        self.assertFalse(res.all_succeeded)

    def test_manifest_no_raw_values(self) -> None:
        res = self._run(_plan([_fred_req()]))
        with open(self.manifest, encoding="utf-8") as fh:
            raw = fh.read()
        self.assertNotIn('"value"', raw)
        self.assertFalse(json.loads(raw)["is_trade_signal"])
        self.assertFalse(res.is_trade_signal)

    def test_no_db_committed_in_repo(self) -> None:
        self._run(_plan([_fred_req()]))
        self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "registry.sqlite")))


if __name__ == "__main__":
    unittest.main()
