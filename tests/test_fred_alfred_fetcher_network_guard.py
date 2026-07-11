"""FRED/ALFRED fetcher guards + offline parsers (Step 64). No real network."""
from __future__ import annotations

import ast
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.providers import fred_alfred_fetcher as FAF  # noqa: E402

NETWORK = {"requests", "urllib", "urllib.request", "http", "http.client", "socket", "httpx", "ssl"}
FRED_FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "fred", "dgs10_sample.csv")
ALFRED_FIXTURE = os.path.join(REPO_ROOT, "tests", "fixtures", "alfred", "walcl_vintage_sample.csv")


class TestFetcherGuard(unittest.TestCase):
    def test_no_network_by_default(self) -> None:
        with self.assertRaises(FAF.MacroNetworkNotAllowedError):
            FAF.fetch_csv_text("https://example.test/x.csv")
        with self.assertRaises(FAF.MacroNetworkNotAllowedError):
            FAF.fetch_csv_text("https://example.test/x.csv", allow_network=False)

    def test_url_builders_deterministic(self) -> None:
        self.assertEqual(FAF.fred_csv_url("DGS10", "2020-01-01", "2026-06-09"),
                         "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10&cosd=2020-01-01&coed=2026-06-09")
        self.assertIn("series_id=WALCL", FAF.alfred_vintage_url("WALCL", "2020-01-01", "2026-06-09"))
        self.assertNotIn("api_key", FAF.alfred_vintage_url("WALCL", "2020-01-01", "2026-06-09"))

    def test_top_level_no_network_imports(self) -> None:
        with open(FAF.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=FAF.__file__)
        top = set()
        for node in tree.body:
            if isinstance(node, ast.Import):
                top.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    top.add(node.module)
        self.assertEqual(top & NETWORK, set())

    def test_parse_fred_fixture(self) -> None:
        with open(FRED_FIXTURE, encoding="utf-8") as fh:
            text = fh.read()
        obs = FAF.parse_fred_csv_text(text, "DGS10", "fred_latest", "fred_macro_latest",
                                      known_at="2026-06-09T09:00:00+00:00")
        self.assertEqual(len(obs), 4)  # the "." row skipped
        self.assertEqual(obs[0].date, "2020-01-02")
        self.assertEqual(obs[0].value, 1.88)
        self.assertFalse(obs[0].metadata["vintage"])

    def test_parse_alfred_fixture_preserves_realtime(self) -> None:
        with open(ALFRED_FIXTURE, encoding="utf-8") as fh:
            text = fh.read()
        obs = FAF.parse_alfred_vintage_csv_text(text, "WALCL", "alfred_vintage", "alfred_macro_vintage")
        self.assertEqual(len(obs), 4)  # one "." value skipped
        self.assertEqual(obs[0].realtime_start, "2020-01-09")
        self.assertEqual(obs[0].realtime_end, "2020-01-15")
        self.assertEqual(obs[0].known_at, "2020-01-09T00:00:00+00:00")  # known_at = vintage release
        self.assertTrue(obs[0].metadata["vintage"])

    def test_parse_alfred_json_fixture(self) -> None:
        with open(os.path.join(REPO_ROOT, "tests", "fixtures", "alfred", "walcl_vintage_sample.json"),
                  encoding="utf-8") as fh:
            text = fh.read()
        obs = FAF.parse_alfred_vintage_json_text(text, "WALCL", "alfred_vintage", "alfred_macro_vintage")
        self.assertEqual(len(obs), 4)  # "." value skipped
        self.assertEqual(obs[0].realtime_start, "2020-01-09")
        self.assertEqual(obs[0].known_at, "2020-01-09T00:00:00+00:00")
        self.assertTrue(obs[0].metadata["vintage"])
        # same observation date, two vintages preserved
        d8 = [o for o in obs if o.date == "2020-01-08"]
        self.assertEqual(len(d8), 2)

    def test_parse_alfred_json_api_error(self) -> None:
        from trading_lab.data.providers.fred_alfred_fetcher import MacroParseError
        with self.assertRaises(MacroParseError):
            FAF.parse_alfred_vintage_json_text('{"error_code":400,"error_message":"Bad Request"}',
                                               "WALCL", "p", "s")

    def test_alfred_url_uses_json_no_key(self) -> None:
        url = FAF.alfred_vintage_url("WALCL", "2020-01-01", "2026-06-09")
        self.assertIn("file_type=json", url)
        self.assertNotIn("api_key", url)

    def test_missing_values_handled(self) -> None:
        obs = FAF.parse_fred_csv_text("observation_date,X\n2020-01-02,.\n2020-01-03,2.0\n",
                                      "X", "p", "s")
        self.assertEqual(len(obs), 1)
        self.assertEqual(obs[0].value, 2.0)

    def test_get_api_key_none_when_absent(self) -> None:
        saved = os.environ.pop("FRED_API_KEY", None)
        try:
            self.assertIsNone(FAF.get_fred_api_key())
        finally:
            if saved is not None:
                os.environ["FRED_API_KEY"] = saved


if __name__ == "__main__":
    unittest.main()
