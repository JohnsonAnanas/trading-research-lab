"""Fetch plan model + validation (Step 53). No network, no fetch, no files."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.fetch_plan import (  # noqa: E402
    FetchPlan,
    FetchRequest,
    NetworkNotAllowedError,
    assert_no_network,
    plan_from_json,
    plan_to_json,
    summarize_plan,
    validate_fetch_plan,
    validate_fetch_request,
)


def _valid_request(**overrides) -> FetchRequest:
    base = dict(
        request_id="req_test",
        provider="stooq",
        source_id="stooq_ohlcv_mvp",
        dataset_name="ohlcv_daily_raw",
        instruments=("SPY", "QQQ"),
        start_date="2020-01-01",
        end_date="2026-06-09",
        known_at_policy="fetch_time_as_known_at_mvp_non_pit",
        survivorship_free=False,
        network_allowed=False,
    )
    base.update(overrides)
    return FetchRequest(**base)


def _valid_plan(**overrides) -> FetchPlan:
    base = dict(
        plan_id="plan_test",
        requests=[_valid_request()],
        requires_explicit_go=True,
        network_allowed=False,
        target_lake_root="data/lake",
        target_registry_path="data/registry.sqlite",
    )
    base.update(overrides)
    return FetchPlan(**base)


class TestFetchRequest(unittest.TestCase):
    def test_valid_request_passes(self) -> None:
        self.assertTrue(validate_fetch_request(_valid_request()).passed)

    def test_empty_instruments_fails(self) -> None:
        self.assertFalse(validate_fetch_request(_valid_request(instruments=())).passed)

    def test_start_after_end_fails(self) -> None:
        r = _valid_request(start_date="2026-06-09", end_date="2020-01-01")
        self.assertFalse(validate_fetch_request(r).passed)

    def test_network_allowed_fails(self) -> None:
        self.assertFalse(validate_fetch_request(_valid_request(network_allowed=True)).passed)

    def test_unknown_source_fails(self) -> None:
        r = _valid_request(source_id="no_such_source", provider="stooq")
        self.assertFalse(validate_fetch_request(r).passed)

    def test_yahoo_source_rejected(self) -> None:
        r = _valid_request(provider="yahoo", source_id="yahoo_crosscheck")
        self.assertFalse(validate_fetch_request(r).passed)

    def test_alpaca_source_rejected(self) -> None:
        r = _valid_request(provider="alpaca", source_id="alpaca_execution_reference")
        self.assertFalse(validate_fetch_request(r).passed)

    def test_bad_output_format_fails(self) -> None:
        self.assertFalse(validate_fetch_request(_valid_request(output_format="csv")).passed)

    def test_empty_known_at_policy_fails(self) -> None:
        self.assertFalse(validate_fetch_request(_valid_request(known_at_policy="")).passed)

    def test_survivorship_false_warns(self) -> None:
        res = validate_fetch_request(_valid_request(survivorship_free=False))
        self.assertTrue(res.passed)
        self.assertTrue(res.warnings)


class TestFetchPlan(unittest.TestCase):
    def test_valid_plan_passes(self) -> None:
        self.assertTrue(validate_fetch_plan(_valid_plan()).passed)

    def test_requires_explicit_go_false_fails(self) -> None:
        self.assertFalse(validate_fetch_plan(_valid_plan(requires_explicit_go=False)).passed)

    def test_network_plan_fails(self) -> None:
        self.assertFalse(validate_fetch_plan(_valid_plan(network_allowed=True)).passed)

    def test_missing_targets_fail(self) -> None:
        self.assertFalse(validate_fetch_plan(_valid_plan(target_lake_root="")).passed)
        self.assertFalse(validate_fetch_plan(_valid_plan(target_registry_path="")).passed)

    def test_empty_requests_fail(self) -> None:
        self.assertFalse(validate_fetch_plan(_valid_plan(requests=[])).passed)

    def test_json_roundtrip(self) -> None:
        plan = _valid_plan()
        restored = plan_from_json(plan_to_json(plan))
        self.assertEqual(restored, plan)

    def test_summary_shape(self) -> None:
        s = summarize_plan(_valid_plan())
        self.assertEqual(s["n_requests"], 1)
        self.assertEqual(s["instruments"], ["SPY", "QQQ"])
        self.assertFalse(s["network_allowed"])


class TestAssertNoNetwork(unittest.TestCase):
    def test_passes_when_disabled(self) -> None:
        assert_no_network(_valid_plan())  # no raise

    def test_fails_when_plan_network_on(self) -> None:
        with self.assertRaises(NetworkNotAllowedError):
            assert_no_network(_valid_plan(network_allowed=True))

    def test_fails_when_any_request_network_on(self) -> None:
        plan = _valid_plan(requests=[_valid_request(network_allowed=True)])
        with self.assertRaises(NetworkNotAllowedError):
            assert_no_network(plan)

    def test_defaults_are_no_network(self) -> None:
        # default constructor values must be no-network.
        r = FetchRequest(
            request_id="r", provider="stooq", source_id="stooq_ohlcv_mvp",
            dataset_name="ohlcv_daily_raw", instruments=("SPY",),
            start_date="2020-01-01", end_date="2026-06-09",
        )
        self.assertFalse(r.network_allowed)
        p = FetchPlan(plan_id="p", requests=[r])
        self.assertFalse(p.network_allowed)
        self.assertTrue(p.requires_explicit_go)


if __name__ == "__main__":
    unittest.main()
