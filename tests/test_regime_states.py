"""Regime state catalogue (Step 49). Pure declarations, no data, no network."""
from __future__ import annotations

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.validation.regime_states import (  # noqa: E402
    ACTIVE_REGIMES,
    ALL_REGIMES,
    NO_CLEAR_SIGNAL,
    SEVERITY_LEVELS,
    UNKNOWN,
    RegimeClassification,
    all_regime_states,
    get_regime_state,
)


class TestRegimeStates(unittest.TestCase):
    def test_regime_catalogue_counts(self) -> None:
        self.assertEqual(len(ALL_REGIMES), 15)  # +no_clear_signal (85) +early_cycle_reflation (95)
        self.assertIn(UNKNOWN, ALL_REGIMES)
        self.assertIn(NO_CLEAR_SIGNAL, ALL_REGIMES)
        self.assertIn("early_cycle_reflation", ALL_REGIMES)

    def test_active_regimes_are_subset_without_sideways_unknown(self) -> None:
        self.assertEqual(len(ACTIVE_REGIMES), 12)  # +early_cycle_reflation (Step 95)
        self.assertTrue(set(ACTIVE_REGIMES).issubset(set(ALL_REGIMES)))
        self.assertNotIn("sideways_choppy", ACTIVE_REGIMES)
        self.assertNotIn(UNKNOWN, ACTIVE_REGIMES)
        self.assertNotIn(NO_CLEAR_SIGNAL, ACTIVE_REGIMES)

    def test_all_states_present(self) -> None:
        ids = {s.regime for s in all_regime_states()}
        self.assertEqual(ids, set(ALL_REGIMES))

    def test_get_unknown_regime_raises(self) -> None:
        with self.assertRaises(KeyError):
            get_regime_state("not_a_regime")

    def test_classification_default_not_trade_signal(self) -> None:
        c = RegimeClassification(asof_date="2026-01-15", primary_regime="growth_risk_on")
        self.assertFalse(c.is_trade_signal)


def _make_state_test(regime):
    def t(self):
        st = get_regime_state(regime)
        self.assertIn(st.severity_default, SEVERITY_LEVELS)
        self.assertTrue(st.typical_causes)
        self.assertTrue(st.transition_indicators)
        if regime not in (UNKNOWN, NO_CLEAR_SIGNAL):  # non-directional states have no core features
            self.assertTrue(st.core_features, msg=f"{regime} has no core_features")
    return t


for _r in ALL_REGIMES:
    setattr(TestRegimeStates, f"test_state_{_r}", _make_state_test(_r))


if __name__ == "__main__":
    unittest.main()
