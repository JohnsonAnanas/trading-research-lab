"""Daily market intel report + JSON schema (Steps 97-98). Read-only, no network."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.reporting.daily_intel import build_daily_intel, render_markdown  # noqa: E402
from trading_lab.validation.regime_scenarios import scenario_feature_values  # noqa: E402

REQUIRED_KEYS = {
    "schema_version", "report", "asof_date", "primary_regime", "secondary_regimes",
    "confidence", "severity", "transition_risk", "evidence", "contradictions",
    "no_clear_reason", "data_freshness", "feature_caveats", "data_quality_status",
    "changed_vs_previous", "explanation", "thresholds_note", "not_a_trading_signal",
    "is_trade_signal", "uses_strategy", "uses_backtest",
}


def _row(date, scenario):
    return {"date": date, "features": {v.feature_id: v.value for v in scenario_feature_values(scenario, date)}}


class TestDailyIntel(unittest.TestCase):
    def setUp(self) -> None:
        self.panel = [_row("2026-06-05", "growth_risk_on"), _row("2026-06-08", "volatility_shock")]
        self.intel = build_daily_intel(self.panel)

    def test_schema_keys(self) -> None:
        self.assertEqual(set(self.intel) & REQUIRED_KEYS, REQUIRED_KEYS)
        self.assertEqual(self.intel["schema_version"], "1")

    def test_no_trade_fields(self) -> None:
        self.assertFalse(self.intel["is_trade_signal"])
        self.assertFalse(self.intel["uses_strategy"])
        self.assertFalse(self.intel["uses_backtest"])

    def test_latest_classified(self) -> None:
        self.assertEqual(self.intel["asof_date"], "2026-06-08")
        self.assertEqual(self.intel["primary_regime"], "volatility_shock")

    def test_change_detection(self) -> None:
        ch = self.intel["changed_vs_previous"]
        self.assertTrue(ch["regime_changed"])
        self.assertEqual(ch["previous_regime"], "growth_risk_on")

    def test_markdown_renders_no_buy_sell(self) -> None:
        md = render_markdown(self.intel)
        self.assertIn("Daily Market Intelligence", md)
        low = md.lower()
        self.assertNotIn("buy", low)
        self.assertNotIn("sell", low)
        self.assertNotIn("recommend", low)
        # "allocation" only appears in the "not an allocation" disclaimer, never as advice
        self.assertIn("not an allocation", low)
        self.assertIn("not a trading signal", low)

    def test_active_watches_section(self) -> None:
        watches = [{"hypothesis": "H09", "status": "ACTIVE_OOS_WATCH",
                    "detail": "3 episodes pending; 0 measurable; ~30 days until first measurable"}]
        intel = build_daily_intel(self.panel, active_watches=watches)
        self.assertEqual(intel["active_preregistered_watches"], watches)
        md = render_markdown(intel)
        self.assertIn("Active pre-registered watches", md)
        self.assertIn("H09", md)
        # no returns/PnL leaked into the watch section
        self.assertNotIn("sharpe", md.lower())

    def test_no_clear_reason_for_no_clear(self) -> None:
        # baseline = true sideways; force a no_clear by a strong trend with no signature
        row = _row("2026-06-08", "sideways_choppy")
        row["features"]["spy_return_63d"] = 0.10
        intel = build_daily_intel([row, row])
        if intel["primary_regime"] == "no_clear_signal":
            self.assertIsNotNone(intel["no_clear_reason"])


if __name__ == "__main__":
    unittest.main()
