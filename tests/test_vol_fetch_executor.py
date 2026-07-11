"""Volatility fetch executor (Step 67): guards + mocked CBOE / FRED fallback."""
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

from trading_lab.data.macro_fetch_plan import MacroSeriesRequest  # noqa: E402
from trading_lab.data.providers import cboe_fetcher as CBOE  # noqa: E402
from trading_lab.data.providers import fred_alfred_fetcher as FAF  # noqa: E402
from trading_lab.data.registry.store import RegistryStore  # noqa: E402
from trading_lab.data.vol_fetch_executor import VolExecError, execute_vol_fetch_plan  # noqa: E402

with open(os.path.join(REPO_ROOT, "tests", "fixtures", "cboe", "vix_history_sample.csv"), encoding="utf-8") as _f:
    CBOE_TEXT = _f.read()
FRED_VIXCLS_TEXT = "observation_date,VIXCLS\n2020-01-02,12.47\n2020-01-03,14.02\n2020-01-06,.\n2020-01-07,13.79\n"


def _vix_req(series):
    return MacroSeriesRequest(
        request_id=f"req_cboe_{series.lower()}", provider="cboe", source_id="cboe_vix_reference",
        series_id=series, feature_ids=("vix_level",) if series == "VIX" else ("vix_term_structure_slope",),
        start_date="2020-01-01", end_date="2026-06-09",
        known_at_policy="cboe_close_known_at_eod_mvp_non_pit", caveats=("access uncertain",))


class TestGuards(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_without_go_fails(self) -> None:
        with self.assertRaises(VolExecError):
            execute_vol_fetch_plan([_vix_req("VIX")], self.lake, self.registry,
                                   allow_network=True, go=False)
        self.assertFalse(os.path.exists(self.lake))

    def test_without_allow_network_fails(self) -> None:
        with self.assertRaises(VolExecError):
            execute_vol_fetch_plan([_vix_req("VIX")], self.lake, self.registry,
                                   allow_network=False, go=True)
        self.assertFalse(os.path.exists(self.lake))


class TestExecution(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.lake = os.path.join(self._tmp.name, "lake")
        self.registry = os.path.join(self._tmp.name, "registry.sqlite")
        self.manifest = os.path.join(self._tmp.name, "m.json")
        self._cboe = CBOE.fetch_csv_text
        self._fred = FAF.fetch_csv_text

    def tearDown(self) -> None:
        CBOE.fetch_csv_text = self._cboe
        FAF.fetch_csv_text = self._fred
        self._tmp.cleanup()

    def _run(self, **kw):
        return execute_vol_fetch_plan([_vix_req("VIX"), _vix_req("VIX3M")], self.lake, self.registry,
                                      self.manifest, allow_network=True, go=True, **kw)

    def test_cboe_success_both(self) -> None:
        CBOE.fetch_csv_text = lambda url, allow_network=False, timeout_seconds=30: CBOE_TEXT
        res = self._run()
        self.assertEqual(set(res.requests_succeeded), {"VIX", "VIX3M"})
        self.assertTrue(res.term_structure_ready)
        for p in res.lake_paths:
            self.assertTrue(os.path.exists(p))

    def test_cboe_fail_fred_fallback_vix_only(self) -> None:
        def cboe_fail(url, allow_network=False, timeout_seconds=30):
            raise CBOE.VolFetchError("CBOE blocked")
        CBOE.fetch_csv_text = cboe_fail
        FAF.fetch_csv_text = lambda url, allow_network=False, timeout_seconds=30: FRED_VIXCLS_TEXT
        res = self._run()
        self.assertIn("VIX", res.requests_succeeded)   # via FRED fallback
        self.assertIn("VIX3M", res.requests_failed)     # never fabricated
        self.assertFalse(res.term_structure_ready)
        # VIX lake path is under provider 'fred'
        self.assertTrue(any(os.path.join("vol", "fred", "VIX") in p for p in res.lake_paths))

    def test_no_fred_fallback_flag(self) -> None:
        def cboe_fail(url, allow_network=False, timeout_seconds=30):
            raise CBOE.VolFetchError("CBOE blocked")
        CBOE.fetch_csv_text = cboe_fail
        res = self._run(allow_fred_fallback=False)
        self.assertIn("VIX", res.requests_failed)
        self.assertIn("VIX3M", res.requests_failed)

    def test_registry_snapshots(self) -> None:
        CBOE.fetch_csv_text = lambda url, allow_network=False, timeout_seconds=30: CBOE_TEXT
        self._run()
        store = RegistryStore(self.registry)
        try:
            n = store.connect().execute("SELECT COUNT(*) AS c FROM dataset_snapshot").fetchone()["c"]
        finally:
            store.close()
        self.assertEqual(n, 2)

    def test_manifest_metadata_no_raw_no_signal(self) -> None:
        CBOE.fetch_csv_text = lambda url, allow_network=False, timeout_seconds=30: CBOE_TEXT
        self._run()
        with open(self.manifest, encoding="utf-8") as fh:
            raw = fh.read()
        man = json.loads(raw)
        self.assertFalse(man["is_trade_signal"])
        self.assertTrue(man["vix3m_never_fabricated"])
        self.assertNotIn('"value"', raw)


if __name__ == "__main__":
    unittest.main()
