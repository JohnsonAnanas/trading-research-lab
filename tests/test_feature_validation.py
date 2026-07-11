"""Static definitions + synthetic values all validate (Step 48)."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.contracts import FEATURE_FAMILIES  # noqa: E402
from trading_lab.features.definitions import all_feature_definitions  # noqa: E402
from trading_lab.features.synthetic import make_values_for_definitions  # noqa: E402
from trading_lab.features.validation import (  # noqa: E402
    validate_feature_definition,
    validate_feature_value,
)


class TestStaticDefinitions(unittest.TestCase):
    def setUp(self) -> None:
        self.defs = all_feature_definitions()

    def test_at_least_24_definitions(self) -> None:
        self.assertGreaterEqual(len(self.defs), 24)

    def test_all_definitions_validate(self) -> None:
        for d in self.defs:
            validate_feature_definition(d)

    def test_every_approved_requires_known_at(self) -> None:
        for d in self.defs:
            if d.status == "approved":
                self.assertTrue(d.requires_known_at, msg=d.feature_id)

    def test_every_definition_has_input_datasets(self) -> None:
        for d in self.defs:
            self.assertTrue(d.input_datasets, msg=d.feature_id)

    def test_every_definition_has_failure_modes(self) -> None:
        for d in self.defs:
            self.assertTrue(d.failure_modes, msg=d.feature_id)

    def test_every_family_in_approved_set(self) -> None:
        for d in self.defs:
            self.assertIn(d.family, FEATURE_FAMILIES, msg=d.feature_id)

    def test_revision_sensitive_have_lag_or_vintage(self) -> None:
        for d in self.defs:
            if d.revision_sensitive:
                self.assertTrue(
                    d.allowed_lag_days is not None or d.metadata.get("vintage_note"),
                    msg=d.feature_id,
                )

    def test_feature_ids_unique(self) -> None:
        ids = [d.feature_id for d in self.defs]
        self.assertEqual(len(ids), len(set(ids)))


class TestSyntheticValues(unittest.TestCase):
    def test_synthetic_values_validate_against_definitions(self) -> None:
        defs = all_feature_definitions()
        values = make_values_for_definitions(defs)
        self.assertEqual(len(values), len(defs))
        for defn, value in zip(defs, values):
            validate_feature_value(value, defn)
            self.assertEqual(value.value_type, defn.output_type)
            self.assertTrue(value.content_hash)


if __name__ == "__main__":
    unittest.main()
