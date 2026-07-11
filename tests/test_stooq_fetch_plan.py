"""Stooq first-fetch plan (Step 53): no network, no files, auditable plan."""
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

from trading_lab.data.fetch_plan import plan_from_json, plan_to_json, validate_fetch_plan  # noqa: E402
from trading_lab.data.providers import stooq_fetch_plan as SFP  # noqa: E402

EXPECTED_INSTRUMENTS = ("SPY", "QQQ", "GLD", "SHY", "TLT", "DBC", "RSP", "HYG")
REPORT_JSON = os.path.join(REPO_ROOT, "reports", "step53_stooq_first_fetch_plan.json")
_FORBIDDEN_NET = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx"}


class TestStooqFetchPlan(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = SFP.build_first_stooq_fetch_plan()

    def test_network_disabled(self) -> None:
        self.assertFalse(self.plan.network_allowed)
        self.assertTrue(all(not r.network_allowed for r in self.plan.requests))

    def test_requires_explicit_go(self) -> None:
        self.assertTrue(self.plan.requires_explicit_go)

    def test_instruments_exact(self) -> None:
        self.assertEqual(tuple(self.plan.requests[0].instruments), EXPECTED_INSTRUMENTS)

    def test_source_id(self) -> None:
        self.assertEqual(self.plan.requests[0].source_id, "stooq_ohlcv_mvp")

    def test_date_range(self) -> None:
        r = self.plan.requests[0]
        self.assertEqual(r.start_date, "2020-01-01")
        self.assertEqual(r.end_date, "2026-06-09")

    def test_known_at_caveat_is_non_pit(self) -> None:
        self.assertEqual(
            self.plan.requests[0].known_at_policy, "fetch_time_as_known_at_mvp_non_pit"
        )

    def test_validate_passes_with_warnings(self) -> None:
        res = validate_fetch_plan(self.plan)
        self.assertTrue(res.passed, msg=res.errors)
        self.assertTrue(res.warnings)  # survivorship_free=False -> warning

    def test_url_builder_returns_string_no_call(self) -> None:
        url = SFP.stooq_url_for_symbol("SPY")
        self.assertIsInstance(url, str)
        self.assertIn("stooq.com", url)
        self.assertIn("spy.us", url)
        self.assertEqual(SFP.stooq_url_for_symbol("QQQ", "weekly").endswith("i=w"), True)

    def test_module_imports_no_network_libs(self) -> None:
        src_path = SFP.__file__
        with open(src_path, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=src_path)
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name.split(".")[0] for a in node.names)
                imported.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imported.add(node.module)
                    imported.add(node.module.split(".")[0])
        self.assertFalse(imported & _FORBIDDEN_NET, msg=imported & _FORBIDDEN_NET)

    def test_committed_json_matches_builder(self) -> None:
        with open(REPORT_JSON, "r", encoding="utf-8") as fh:
            on_disk = json.load(fh)
        regenerated = json.loads(plan_to_json(self.plan))
        self.assertEqual(on_disk, regenerated)
        # and it round-trips back to an equal plan object
        self.assertEqual(plan_from_json(plan_to_json(self.plan)), self.plan)

    def test_no_target_files_created(self) -> None:
        # building/validating the plan must not create the target paths.
        lake_before = os.path.exists(self.plan.target_lake_root)
        reg_before = os.path.exists(self.plan.target_registry_path)
        SFP.build_first_stooq_fetch_plan()
        validate_fetch_plan(self.plan)
        self.assertEqual(os.path.exists(self.plan.target_lake_root), lake_before)
        self.assertEqual(os.path.exists(self.plan.target_registry_path), reg_before)


if __name__ == "__main__":
    unittest.main()
