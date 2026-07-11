"""FRED/ALFRED macro plan builder (Step 63). No network, deterministic."""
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

from trading_lab.data.macro_fetch_plan import plan_from_json, plan_to_json, validate_macro_fetch_plan  # noqa: E402
from trading_lab.data.providers import cboe_fetch_plan as CBOE  # noqa: E402
from trading_lab.data.providers import fred_alfred_fetch_plan as FA  # noqa: E402
from trading_lab.features.definitions import all_feature_definitions  # noqa: E402

ALFRED_SERIES = {"WALCL", "RRPONTSYD", "WTREGEN", "NFCI", "BAMLH0A0HYM2", "BAMLC0A0CM", "T5YIE"}
FRED_LATEST_SERIES = {"DGS10", "DGS2", "SOFR"}
REPORT_JSON = os.path.join(REPO_ROOT, "reports", "step63_macro_fetch_plan.json")
NETWORK = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}


def _top_imports(mod):
    with open(mod.__file__, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=mod.__file__)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                names.add(node.module)
    return names


class TestFredAlfredPlan(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = FA.build_first_macro_fetch_plan()
        self.by_series = {r.series_id: r for r in self.plan.requests}

    def test_alfred_series_present(self) -> None:
        self.assertTrue(ALFRED_SERIES.issubset(set(self.by_series)), msg=ALFRED_SERIES - set(self.by_series))

    def test_fred_latest_present_with_caveat(self) -> None:
        for sid in FRED_LATEST_SERIES:
            r = self.by_series[sid]
            self.assertEqual(r.source_id, "fred_macro_latest")
            self.assertFalse(r.vintage_required)
            self.assertTrue(r.caveats)
            self.assertTrue(r.metadata.get("vintage_false_justification"))

    def test_alfred_source_id_and_vintage(self) -> None:
        for sid in ALFRED_SERIES:
            r = self.by_series[sid]
            self.assertEqual(r.source_id, "alfred_macro_vintage")
            self.assertTrue(r.vintage_required)
            self.assertTrue(r.point_in_time_support)

    def test_each_request_maps_to_step48_feature(self) -> None:
        catalogue = {d.feature_id for d in all_feature_definitions()}
        for r in self.plan.requests:
            self.assertTrue(r.feature_ids)
            self.assertTrue(set(r.feature_ids).issubset(catalogue),
                            msg=f"{r.series_id}: {set(r.feature_ids) - catalogue}")

    def test_plan_validates(self) -> None:
        res = validate_macro_fetch_plan(self.plan)
        self.assertTrue(res.passed, msg=res.errors)

    def test_no_network_imports(self) -> None:
        self.assertEqual(_top_imports(FA) & NETWORK, set())
        self.assertEqual(_top_imports(CBOE) & NETWORK, set())

    def test_deterministic(self) -> None:
        self.assertEqual(plan_to_json(FA.build_first_macro_fetch_plan()), plan_to_json(self.plan))

    def test_committed_json_matches_builder(self) -> None:
        with open(REPORT_JSON, encoding="utf-8") as fh:
            on_disk = json.load(fh)
        self.assertEqual(on_disk, json.loads(plan_to_json(self.plan)))
        self.assertEqual(plan_from_json(plan_to_json(self.plan)), self.plan)


if __name__ == "__main__":
    unittest.main()
