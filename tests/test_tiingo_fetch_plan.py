"""Tiingo first-fetch plan (Step 56): no network, no token read, audited plan."""
from __future__ import annotations

import ast
import json
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.fetch_plan import (  # noqa: E402
    assert_no_network,
    plan_from_json,
    plan_to_json,
    validate_fetch_plan,
)
from trading_lab.data.providers import tiingo_fetch_plan as TFP  # noqa: E402
from trading_lab.data.source_policy import validate_source_for_ohlcv_ingestion  # noqa: E402

EXPECTED_INSTRUMENTS = ("SPY", "QQQ", "GLD", "SHY", "TLT", "DBC", "RSP", "HYG")
REPORT_JSON = os.path.join(REPO_ROOT, "reports", "step56_tiingo_first_fetch_plan.json")
NETWORK_MODULES = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}


class TestTiingoFetchPlan(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = TFP.build_first_tiingo_fetch_plan()

    def test_network_disabled(self) -> None:
        self.assertFalse(self.plan.network_allowed)
        assert_no_network(self.plan)  # no raise

    def test_requires_explicit_go(self) -> None:
        self.assertTrue(self.plan.requires_explicit_go)

    def test_instruments_exact(self) -> None:
        self.assertEqual(tuple(self.plan.requests[0].instruments), EXPECTED_INSTRUMENTS)

    def test_source_and_dates(self) -> None:
        r = self.plan.requests[0]
        self.assertEqual(r.source_id, "tiingo_ohlcv_actions")
        self.assertEqual(r.start_date, "2020-01-01")
        self.assertEqual(r.end_date, "2026-06-09")

    def test_token_documented_in_metadata(self) -> None:
        md = self.plan.requests[0].metadata
        self.assertTrue(md["token_required"])
        self.assertEqual(md["token_env_var"], "TIINGO_API_TOKEN")

    def test_validate_passes_with_warnings(self) -> None:
        res = validate_fetch_plan(self.plan)
        self.assertTrue(res.passed, msg=res.errors)
        self.assertTrue(res.warnings)

    def test_source_policy_accepts_programmatic(self) -> None:
        defn = validate_source_for_ohlcv_ingestion("tiingo_ohlcv_actions", usage="programmatic_fetch")
        self.assertEqual(defn.provider, "tiingo")

    def test_url_builder_string_only_no_token(self) -> None:
        url = TFP.tiingo_eod_url("SPY", "2020-01-01", "2026-06-09")
        self.assertIsInstance(url, str)
        self.assertIn("api.tiingo.com", url)
        self.assertNotIn("token", url.lower())

    def test_module_imports_no_network(self) -> None:
        with open(TFP.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=TFP.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    names.add(node.module)
        self.assertEqual(names & NETWORK_MODULES, set())

    def test_module_does_not_read_token(self) -> None:
        with open(TFP.__file__, encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn("os.environ", src)
        self.assertNotIn("getenv", src)

    def test_committed_json_matches_builder(self) -> None:
        with open(REPORT_JSON, encoding="utf-8") as fh:
            on_disk = json.load(fh)
        self.assertEqual(on_disk, json.loads(plan_to_json(self.plan)))
        self.assertEqual(plan_from_json(plan_to_json(self.plan)), self.plan)


if __name__ == "__main__":
    unittest.main()
