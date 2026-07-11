"""First read-only regime snapshot (Step 71). Synthetic panel, no network, no signal."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.validation.regime_scenarios import scenario_feature_values  # noqa: E402
from trading_lab.validation.regime_snapshot import (  # noqa: E402
    BLOCKED_NO_SNAPSHOT,
    build_readonly_regime_snapshot,
)


def _panel_from_scenario(name, status="WARN"):
    fvs = scenario_feature_values(name, "2026-06-08")
    features = {v.feature_id: {"value": v.value, "group": "test",
                               "caveats": ["known_at=fetch_time MVP (non-PIT)"],
                               "reference_date": "2026-06-08"} for v in fvs}
    return {"panel_status": status, "features": features, "n_features": len(features)}


class TestRegimeSnapshot(unittest.TestCase):
    def test_growth_scenario_snapshot(self) -> None:
        snap = build_readonly_regime_snapshot(_panel_from_scenario("growth_risk_on"))
        self.assertEqual(snap["status"], "READ_ONLY_SNAPSHOT")
        self.assertEqual(snap["primary_regime"], "growth_risk_on")
        self.assertFalse(snap["is_trade_signal"])
        self.assertTrue(snap["thresholds_illustrative"])

    def test_explanation_disclaims_signal(self) -> None:
        snap = build_readonly_regime_snapshot(_panel_from_scenario("credit_stress"))
        self.assertIn("NOT a trading signal", snap["explanation"])
        self.assertIn("ILLUSTRATIVE", snap["thresholds_note"])

    def test_blocked_panel_no_snapshot(self) -> None:
        snap = build_readonly_regime_snapshot(_panel_from_scenario("growth_risk_on", status="BLOCKED"))
        self.assertEqual(snap["status"], BLOCKED_NO_SNAPSHOT)
        self.assertIsNone(snap["primary_regime"])
        self.assertFalse(snap["is_trade_signal"])

    def test_data_caveats_aggregated(self) -> None:
        snap = build_readonly_regime_snapshot(_panel_from_scenario("growth_risk_on"))
        self.assertTrue(any("non-PIT" in c for c in snap["data_caveats"]))

    def test_missing_critical_features_unknown(self) -> None:
        panel = {"panel_status": "WARN",
                 "features": {"vix_level": {"value": 18.0, "caveats": [], "reference_date": "2026-06-08"}}}
        snap = build_readonly_regime_snapshot(panel)
        self.assertEqual(snap["primary_regime"], "unknown")
        self.assertFalse(snap["is_trade_signal"])

    def test_no_buy_sell_words(self) -> None:
        snap = build_readonly_regime_snapshot(_panel_from_scenario("recovery"))
        blob = (snap["explanation"] + " " + snap["thresholds_note"]).lower()
        self.assertNotIn("buy", blob)
        self.assertNotIn("sell", blob)


if __name__ == "__main__":
    unittest.main()
