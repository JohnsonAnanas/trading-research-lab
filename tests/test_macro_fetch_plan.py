"""Macro fetch plan model + validation (Step 63). No network, no data, no token."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.fetch_plan import NetworkNotAllowedError  # noqa: E402
from trading_lab.data.macro_fetch_plan import (  # noqa: E402
    MacroFetchPlan,
    MacroSeriesRequest,
    assert_no_network,
    plan_from_json,
    plan_to_json,
    summarize_macro_plan,
    validate_macro_fetch_plan,
    validate_macro_series_request,
)


def _alfred(**ov) -> MacroSeriesRequest:
    base = dict(
        request_id="req_alfred_walcl", provider="alfred", source_id="alfred_macro_vintage",
        series_id="WALCL", feature_ids=("net_liquidity_walcl_rrp_tga",),
        start_date="2020-01-01", end_date="2026-06-09", frequency="weekly",
        vintage_required=True, point_in_time_support=True, revision_sensitive=True,
        known_at_policy="alfred_vintage_known_at_release_time", caveats=("vintage",),
    )
    base.update(ov)
    return MacroSeriesRequest(**base)


def _fred(**ov) -> MacroSeriesRequest:
    base = dict(
        request_id="req_fred_dgs10", provider="fred", source_id="fred_macro_latest",
        series_id="DGS10", feature_ids=("dgs10_level",), start_date="2020-01-01",
        end_date="2026-06-09", vintage_required=False, known_at_policy="fred_latest",
        caveats=("quasi-final",), metadata={"vintage_false_justification": "daily, near-final"},
    )
    base.update(ov)
    return MacroSeriesRequest(**base)


def _plan(requests=None, **ov) -> MacroFetchPlan:
    base = dict(
        plan_id="plan_test", requests=requests or [_alfred()], requires_explicit_go=True,
        network_allowed=False, target_lake_root="data/lake",
        target_registry_path="data/registry.sqlite",
    )
    base.update(ov)
    return MacroFetchPlan(**base)


class TestMacroRequest(unittest.TestCase):
    def test_valid_alfred_passes(self) -> None:
        self.assertTrue(validate_macro_series_request(_alfred()).passed)

    def test_alfred_without_vintage_fails(self) -> None:
        self.assertFalse(validate_macro_series_request(_alfred(vintage_required=False)).passed)

    def test_fred_latest_without_justification_fails(self) -> None:
        self.assertFalse(validate_macro_series_request(_fred(metadata={})).passed)

    def test_fred_latest_with_justification_passes(self) -> None:
        self.assertTrue(validate_macro_series_request(_fred()).passed)

    def test_network_allowed_fails(self) -> None:
        self.assertFalse(validate_macro_series_request(_alfred(network_allowed=True)).passed)

    def test_unknown_source_fails(self) -> None:
        self.assertFalse(validate_macro_series_request(
            _alfred(source_id="nope", provider="alfred")).passed)

    def test_yahoo_rejected(self) -> None:
        self.assertFalse(validate_macro_series_request(
            _alfred(provider="yahoo", source_id="yahoo_crosscheck", vintage_required=True)).passed)

    def test_cboe_without_caveat_fails(self) -> None:
        req = MacroSeriesRequest(
            request_id="r", provider="cboe", source_id="cboe_vix_reference", series_id="VIX",
            feature_ids=("vix_level",), start_date="2020-01-01", end_date="2026-06-09",
            known_at_policy="cboe", caveats=(),
        )
        self.assertFalse(validate_macro_series_request(req).passed)


class TestMacroPlan(unittest.TestCase):
    def test_valid_plan_passes(self) -> None:
        self.assertTrue(validate_macro_fetch_plan(_plan()).passed)

    def test_requires_go_false_fails(self) -> None:
        self.assertFalse(validate_macro_fetch_plan(_plan(requires_explicit_go=False)).passed)

    def test_network_plan_fails(self) -> None:
        self.assertFalse(validate_macro_fetch_plan(_plan(network_allowed=True)).passed)

    def test_missing_targets_fail(self) -> None:
        self.assertFalse(validate_macro_fetch_plan(_plan(target_lake_root="")).passed)

    def test_json_roundtrip(self) -> None:
        plan = _plan([_alfred(), _fred()])
        self.assertEqual(plan_from_json(plan_to_json(plan)), plan)

    def test_summary_shape(self) -> None:
        s = summarize_macro_plan(_plan([_alfred(), _fred()]))
        self.assertEqual(s["n_requests"], 2)
        self.assertEqual(s["n_vintage_required"], 1)
        self.assertIn("WALCL", s["series"])

    def test_assert_no_network_passes(self) -> None:
        assert_no_network(_plan())

    def test_assert_no_network_fails(self) -> None:
        with self.assertRaises(NetworkNotAllowedError):
            assert_no_network(_plan([_alfred(network_allowed=True)]))


if __name__ == "__main__":
    unittest.main()
