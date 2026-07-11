"""No-lookahead validation harness (Step 51): catches deliberate temporal leaks."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.calculators import describe_calculator  # noqa: E402
from trading_lab.features.synthetic import make_feature_value  # noqa: E402
from trading_lab.features.time_series import make_synthetic_series  # noqa: E402
from trading_lab.validation.no_lookahead import (  # noqa: E402
    LookaheadError,
    assert_no_lookahead,
    detect_current_bar_leakage,
    validate_feature_values_no_lookahead,
    validate_series_no_lookahead,
)

ASOF = "2026-01-15"


def _violation_types(result):
    return {v.violation_type for v in result.violations}


class TestNoLookaheadFeatureValues(unittest.TestCase):
    def test_clean_values_pass(self) -> None:
        values = [make_feature_value("f_a"), make_feature_value("f_b")]
        result = validate_feature_values_no_lookahead(values, ASOF)
        self.assertTrue(result.passed)
        self.assertEqual(result.checked_count, 2)

    def test_known_at_after_asof_caught(self) -> None:
        v = make_feature_value("late", asof_date="2026-01-20")  # known_at on 01-20
        result = validate_feature_values_no_lookahead([v], ASOF)
        self.assertFalse(result.passed)
        self.assertIn("known_at_after_asof", _violation_types(result))

    def test_event_time_after_asof_caught(self) -> None:
        v = make_feature_value("evt")
        v.event_time = "2026-02-01T21:00:00+00:00"
        v.known_at = "2026-02-01T23:00:00+00:00"
        result = validate_feature_values_no_lookahead([v], ASOF)
        self.assertFalse(result.passed)
        self.assertIn("event_time_after_asof", _violation_types(result))

    def test_missing_source_snapshot_caught(self) -> None:
        v = make_feature_value("nolineage", source_snapshot_id="")
        result = validate_feature_values_no_lookahead([v], ASOF)
        self.assertIn("missing_source_snapshot_id", _violation_types(result))

    def test_known_at_before_event_time_caught(self) -> None:
        v = make_feature_value("inverted")
        v.event_time = "2026-01-15T23:00:00+00:00"
        v.known_at = "2026-01-15T21:00:00+00:00"
        result = validate_feature_values_no_lookahead([v], ASOF)
        self.assertIn("known_at_before_event_time", _violation_types(result))

    def test_assert_raises_on_violation(self) -> None:
        bad = make_feature_value("late", asof_date="2026-02-01")
        with self.assertRaises(LookaheadError):
            assert_no_lookahead([bad], ASOF)

    def test_assert_passes_on_clean(self) -> None:
        ok = make_feature_value("ok")
        result = assert_no_lookahead([ok], ASOF)
        self.assertTrue(result.passed)


class TestNoLookaheadSeries(unittest.TestCase):
    def test_clean_series_passes(self) -> None:
        s = make_synthetic_series("s", "2026-01-10", [1.0, 2.0, 3.0])
        result = validate_series_no_lookahead(s, ASOF)
        self.assertTrue(result.passed)
        self.assertEqual(result.checked_count, 3)

    def test_future_point_caught(self) -> None:
        s = make_synthetic_series("s", "2026-01-10", [1.0] * 10)  # dates 01-10..01-19
        result = validate_series_no_lookahead(s, ASOF)  # asof 01-15 -> 01-16+ are future
        self.assertFalse(result.passed)
        self.assertIn("known_at_after_asof", _violation_types(result))


class TestCurrentBarLeakage(unittest.TestCase):
    def test_leakage_flagged_when_should_exclude_but_includes(self) -> None:
        meta = describe_calculator("simple_moving_average", excludes_current_bar=False)
        result = detect_current_bar_leakage(meta)
        self.assertFalse(result.passed)
        self.assertIn("current_bar_leakage", _violation_types(result))

    def test_no_leakage_when_correct(self) -> None:
        meta = describe_calculator("simple_moving_average", excludes_current_bar=True)
        self.assertTrue(detect_current_bar_leakage(meta).passed)

    def test_returns_calculator_not_flagged(self) -> None:
        # simple_return legitimately uses the current bar
        meta = describe_calculator("simple_return", excludes_current_bar=False)
        self.assertTrue(detect_current_bar_leakage(meta).passed)


if __name__ == "__main__":
    unittest.main()
