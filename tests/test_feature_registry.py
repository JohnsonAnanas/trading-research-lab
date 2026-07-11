"""In-memory feature registry (Step 48): register/get/list + feature sets."""
from __future__ import annotations

import dataclasses
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.contracts import FeatureSetDefinition  # noqa: E402
from trading_lab.features.definitions import (  # noqa: E402
    REGIME_MONITOR_FEATURE_SET_ID,
    all_feature_definitions,
    build_default_registry,
    get_feature_definition,
)
from trading_lab.features.registry import FeatureRegistry, FeatureRegistryError  # noqa: E402
from trading_lab.features.validation import FeatureValidationError  # noqa: E402


class TestFeatureRegistry(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = FeatureRegistry()
        self.spy = get_feature_definition("spy_return_63d")

    def test_register_and_get(self) -> None:
        self.reg.register_definition(self.spy)
        self.assertIs(self.reg.get_definition("spy_return_63d"), self.spy)
        self.assertIsNone(self.reg.get_definition("nope"))

    def test_reregister_identical_is_noop(self) -> None:
        self.reg.register_definition(self.spy)
        self.reg.register_definition(self.spy)  # no raise
        self.assertEqual(len(self.reg.all_definitions()), 1)

    def test_duplicate_conflicting_rejected(self) -> None:
        self.reg.register_definition(self.spy)
        conflicting = dataclasses.replace(self.spy, lookback_days=21)
        with self.assertRaises(FeatureRegistryError):
            self.reg.register_definition(conflicting)

    def test_list_by_family(self) -> None:
        reg = build_default_registry()
        rates = reg.list_by_family("rates")
        ids = {d.feature_id for d in rates}
        self.assertIn("dgs10_level", ids)
        self.assertIn("yield_curve_10y_2y", ids)
        for d in rates:
            self.assertEqual(d.family, "rates")

    def test_list_approved(self) -> None:
        reg = build_default_registry()
        approved = reg.list_approved()
        ids = {d.feature_id for d in approved}
        # sector_dispersion_63d is the one 'proposed' definition.
        self.assertNotIn("sector_dispersion_63d", ids)
        self.assertIn("vix_level", ids)
        self.assertEqual(len(approved), len(all_feature_definitions()) - 1)

    def test_feature_set_with_known_ids_passes(self) -> None:
        reg = build_default_registry()
        fs = FeatureSetDefinition(
            feature_set_id="fs_test", name="t", version="1",
            feature_ids=("vix_level", "hy_oas_level"),
        )
        self.assertEqual(reg.register_feature_set(fs), "fs_test")
        self.assertIs(reg.get_feature_set("fs_test"), fs)

    def test_feature_set_with_unknown_ids_fails(self) -> None:
        reg = build_default_registry()
        fs = FeatureSetDefinition(
            feature_set_id="fs_bad", name="t", version="1",
            feature_ids=("vix_level", "does_not_exist"),
        )
        with self.assertRaises(FeatureValidationError):
            reg.register_feature_set(fs)

    def test_regime_monitor_set_has_at_least_20_features(self) -> None:
        reg = build_default_registry()
        fs = reg.get_feature_set(REGIME_MONITOR_FEATURE_SET_ID)
        self.assertIsNotNone(fs)
        self.assertGreaterEqual(len(fs.feature_ids), 20)
        self.assertTrue(fs.definition_hash)


if __name__ == "__main__":
    unittest.main()
