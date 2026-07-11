"""Feature contracts + validation (Step 48): definitions, values, hashing.

Pure contract checks on synthetic/hand-built records. No data, no network.
"""
from __future__ import annotations

import dataclasses
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.contracts import FeatureDefinition  # noqa: E402
from trading_lab.features.synthetic import make_feature_value  # noqa: E402
from trading_lab.features.validation import (  # noqa: E402
    FeatureValidationError,
    compute_feature_definition_hash,
    compute_feature_value_hash,
    validate_feature_definition,
    validate_feature_value,
)


def _valid_definition(**overrides) -> FeatureDefinition:
    base = dict(
        feature_id="example_feature",
        name="Example feature",
        family="price_trend",
        description="A valid example.",
        input_datasets=("stooq_ohlcv_mvp:SPY",),
        output_type="float",
        frequency="daily",
        lookback_days=63,
        requires_known_at=True,
        point_in_time_safe=True,
        revision_sensitive=False,
        allowed_lag_days=1,
        owner="regime_monitor",
        version="0.1.0",
        status="approved",
        formula_description="ln(close[t]/close[t-63]).",
        failure_modes=("single-window fragility",),
        metadata={},
    )
    base.update(overrides)
    return FeatureDefinition(**base)


class TestFeatureDefinition(unittest.TestCase):
    def test_valid_definition_passes(self) -> None:
        defn = _valid_definition()
        self.assertIs(validate_feature_definition(defn), defn)

    def test_invalid_feature_id_fails(self) -> None:
        for bad in ("", "Bad-Id", "1starts_digit", "has space"):
            with self.assertRaises(FeatureValidationError):
                validate_feature_definition(_valid_definition(feature_id=bad))

    def test_approved_with_pit_false_fails(self) -> None:
        with self.assertRaises(FeatureValidationError):
            validate_feature_definition(
                _valid_definition(status="approved", point_in_time_safe=False)
            )

    def test_proposed_with_pit_false_allowed(self) -> None:
        # only *approved* requires PIT-safe; proposed may still be unsafe.
        defn = _valid_definition(status="proposed", point_in_time_safe=False)
        self.assertIs(validate_feature_definition(defn), defn)

    def test_approved_without_known_at_fails(self) -> None:
        with self.assertRaises(FeatureValidationError):
            validate_feature_definition(
                _valid_definition(status="approved", requires_known_at=False)
            )

    def test_unknown_family_fails(self) -> None:
        with self.assertRaises(FeatureValidationError):
            validate_feature_definition(_valid_definition(family="not_a_family"))

    def test_revision_sensitive_needs_lag_or_vintage(self) -> None:
        with self.assertRaises(FeatureValidationError):
            validate_feature_definition(
                _valid_definition(revision_sensitive=True, allowed_lag_days=None)
            )
        # vintage_note in metadata satisfies the rule
        ok = _valid_definition(
            revision_sensitive=True, allowed_lag_days=None,
            metadata={"vintage_note": "ALFRED vintage required"},
        )
        self.assertIs(validate_feature_definition(ok), ok)

    def test_empty_input_datasets_fails(self) -> None:
        with self.assertRaises(FeatureValidationError):
            validate_feature_definition(_valid_definition(input_datasets=()))

    def test_empty_failure_modes_fails(self) -> None:
        with self.assertRaises(FeatureValidationError):
            validate_feature_definition(_valid_definition(failure_modes=()))


class TestFeatureValue(unittest.TestCase):
    def test_valid_value_passes(self) -> None:
        fv = make_feature_value()
        self.assertIs(validate_feature_value(fv), fv)

    def test_known_at_before_event_time_fails(self) -> None:
        fv = make_feature_value(
            event_hour="T23:00:00+00:00", known_hour="T21:00:00+00:00"
        )
        with self.assertRaises(FeatureValidationError):
            validate_feature_value(fv)

    def test_missing_source_snapshot_id_fails(self) -> None:
        fv = make_feature_value(source_snapshot_id="")
        with self.assertRaises(FeatureValidationError):
            validate_feature_value(fv)

    def test_none_value_fails(self) -> None:
        fv = make_feature_value(value=None)
        with self.assertRaises(FeatureValidationError):
            validate_feature_value(fv)

    def test_asof_after_known_at_fails_without_flag(self) -> None:
        fv = make_feature_value(asof_date="2026-01-15")
        fv.known_at = "2026-01-10T23:00:00+00:00"  # known before asof date
        with self.assertRaises(FeatureValidationError):
            validate_feature_value(fv)

    def test_definition_id_mismatch_fails(self) -> None:
        fv = make_feature_value(feature_id="abc")
        defn = _valid_definition(feature_id="xyz")
        with self.assertRaises(FeatureValidationError):
            validate_feature_value(fv, defn)


class TestHashing(unittest.TestCase):
    def test_definition_hash_deterministic(self) -> None:
        a = _valid_definition()
        b = _valid_definition()
        self.assertEqual(
            compute_feature_definition_hash(a), compute_feature_definition_hash(b)
        )

    def test_definition_hash_changes_on_content(self) -> None:
        a = _valid_definition()
        b = _valid_definition(lookback_days=21)
        self.assertNotEqual(
            compute_feature_definition_hash(a), compute_feature_definition_hash(b)
        )

    def test_value_hash_deterministic_and_excludes_content_hash(self) -> None:
        fv = make_feature_value()
        h1 = compute_feature_value_hash(fv)
        fv2 = dataclasses.replace(fv, content_hash="something-else")
        self.assertEqual(h1, compute_feature_value_hash(fv2))


if __name__ == "__main__":
    unittest.main()
