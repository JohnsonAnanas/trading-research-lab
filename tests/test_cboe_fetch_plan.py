"""CBOE VIX/VIX3M plan builder (Step 63). No network."""
from __future__ import annotations

import ast
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.macro_fetch_plan import validate_macro_series_request  # noqa: E402
from trading_lab.data.providers import cboe_fetch_plan as CBOE  # noqa: E402
from trading_lab.data.providers.fred_alfred_fetch_plan import build_first_macro_fetch_plan  # noqa: E402

NETWORK = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}


class TestCboePlan(unittest.TestCase):
    def test_vix_and_vix3m_in_first_plan(self) -> None:
        series = {r.series_id for r in build_first_macro_fetch_plan().requests}
        self.assertIn("VIX", series)
        self.assertIn("VIX3M", series)

    def test_vix_request_maps_features(self) -> None:
        r = CBOE.build_cboe_vix_request("VIX", ("vix_level", "vix_change_20d",
                                                "vix_term_structure_slope"),
                                        "2020-01-01", "2026-06-09")
        self.assertEqual(r.source_id, "cboe_vix_reference")
        self.assertIn("vix_level", r.feature_ids)

    def test_network_disabled(self) -> None:
        r = CBOE.build_cboe_vix_request("VIX3M", ("vix_term_structure_slope",),
                                        "2020-01-01", "2026-06-09")
        self.assertFalse(r.network_allowed)
        self.assertTrue(r.requires_explicit_go)

    def test_access_caveat_present(self) -> None:
        r = CBOE.build_cboe_vix_request("VIX", ("vix_level",), "2020-01-01", "2026-06-09")
        self.assertTrue(r.caveats)
        self.assertTrue(any("access" in c.lower() for c in r.caveats))
        self.assertTrue(validate_macro_series_request(r).passed)

    def test_url_string_only(self) -> None:
        url = CBOE.cboe_url_for_series("VIX")
        self.assertIsInstance(url, str)
        self.assertIn("cboe.com", url)

    def test_no_network_imports(self) -> None:
        with open(CBOE.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=CBOE.__file__)
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    names.add(node.module)
        self.assertEqual(names & NETWORK, set())


if __name__ == "__main__":
    unittest.main()
