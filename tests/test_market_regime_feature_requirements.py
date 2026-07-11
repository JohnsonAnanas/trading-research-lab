"""Regime->feature matrix (CSV) and requirements summary (JSON) (Step 48).

Verifies the report artefacts are coherent with the static definitions. No data,
no network, no calculation.
"""
from __future__ import annotations

import csv
import json
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.definitions import (  # noqa: E402
    REGIME_MONITOR_FEATURE_SET_ID,
    all_feature_definitions,
)

CSV_PATH = os.path.join(REPO_ROOT, "reports", "step48_market_regime_feature_matrix.csv")
JSON_PATH = os.path.join(REPO_ROOT, "reports", "step48_feature_requirements.json")

MAJOR_REGIMES = {
    "growth_risk_on",
    "broadening_cyclical",
    "inflation_commodity",
    "rates_stress",
    "credit_stress",
    "liquidity_stress",
    "volatility_shock",
    "recession",
    "recovery",
}


def _load_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _families_for(rows, regime):
    return {r["feature_family"] for r in rows if r["regime"] == regime}


def _feature_ids_for(rows, regime):
    return {r["feature_id"] for r in rows if r["regime"] == regime}


class TestRegimeMatrix(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = _load_rows()

    def test_csv_exists_and_covers_major_regimes(self) -> None:
        self.assertTrue(self.rows)
        regimes = {r["regime"] for r in self.rows}
        self.assertTrue(MAJOR_REGIMES.issubset(regimes), msg=MAJOR_REGIMES - regimes)

    def test_expected_columns(self) -> None:
        expected = {
            "regime", "feature_family", "feature_id", "signal_role",
            "expected_direction", "source_dataset", "frequency",
            "pit_requirement", "false_signal_risk", "priority", "notes",
        }
        self.assertEqual(set(self.rows[0].keys()), expected)

    def test_growth_risk_on_has_trend_leadership_risk_appetite(self) -> None:
        fams = _families_for(self.rows, "growth_risk_on")
        self.assertTrue({"price_trend", "leadership", "risk_appetite"}.issubset(fams))

    def test_credit_stress_has_credit_volatility_liquidity(self) -> None:
        fams = _families_for(self.rows, "credit_stress")
        self.assertTrue({"credit", "volatility", "liquidity"}.issubset(fams))

    def test_liquidity_stress_has_liquidity_rates_credit(self) -> None:
        fams = _families_for(self.rows, "liquidity_stress")
        self.assertTrue({"liquidity", "rates", "credit"}.issubset(fams))

    def test_inflation_commodity_has_inflation_rates_and_commodity(self) -> None:
        fams = _families_for(self.rows, "inflation_commodity")
        self.assertTrue({"inflation", "rates"}.issubset(fams))
        ids = _feature_ids_for(self.rows, "inflation_commodity")
        self.assertTrue(any("commodity" in fid for fid in ids))

    def test_feature_ids_reference_known_definitions(self) -> None:
        known = {d.feature_id for d in all_feature_definitions()}
        for r in self.rows:
            self.assertIn(r["feature_id"], known, msg=r["feature_id"])


class TestRequirementsJson(unittest.TestCase):
    def setUp(self) -> None:
        with open(JSON_PATH, encoding="utf-8") as fh:
            self.summary = json.load(fh)
        self.defs = all_feature_definitions()

    def test_counts_match_static_definitions(self) -> None:
        self.assertEqual(self.summary["n_feature_definitions"], len(self.defs))
        self.assertEqual(
            self.summary["n_feature_families"], len({d.family for d in self.defs})
        )

    def test_approved_features_match(self) -> None:
        approved = {d.feature_id for d in self.defs if d.status == "approved"}
        self.assertEqual(set(self.summary["approved_features"]), approved)

    def test_regime_feature_set_id_matches(self) -> None:
        self.assertEqual(
            self.summary["regime_monitor_feature_set"], REGIME_MONITOR_FEATURE_SET_ID
        )

    def test_has_critical_dependencies_and_not_implemented(self) -> None:
        self.assertTrue(self.summary["critical_data_dependencies"])
        self.assertTrue(self.summary["not_implemented_yet"])


if __name__ == "__main__":
    unittest.main()
