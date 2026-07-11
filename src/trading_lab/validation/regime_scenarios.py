"""Synthetic regime scenarios (Step 49, stdlib only).

One hand-built scenario per regime (+ ``unknown_missing_features``), expressed as
synthetic :class:`FeatureValue` rows (Step 48). **No real prices, no market data,
no network.** Values are chosen so the monitor's illustrative rules select the
intended regime; they are not realistic market levels.
"""
from __future__ import annotations

from typing import Dict, List

from ..features.contracts import FeatureValue
from ..features.definitions import get_feature_definition
from ..features.synthetic import make_feature_value

# Neutral baseline: every required feature present, no signature firing
# (-> the monitor would report sideways_choppy for the baseline alone).
_BASELINE: Dict[str, object] = {
    "spy_price_above_sma200": True,
    "qqq_price_above_sma200": True,
    "spy_return_63d": 0.0,
    "qqq_return_63d": 0.05,
    "vix_level": 18.0,
    "vix_change_20d": 0.0,
    "vix_term_structure_slope": 0.05,
    "hy_oas_level": 350.0,
    "hy_oas_change_20d": 0.0,
    "ig_oas_change_20d": 0.0,
    "yield_curve_10y_2y": 0.3,
    "dgs10_change_20d": 0.0,
    "dgs10_level": 4.0,
    "net_liquidity_change_4w": 0.0,
    "sofr_level": 5.0,
    "financial_conditions_nfci": 0.0,
    "breakeven_5y": 2.3,
    "breakeven_5y_change_63d": 0.0,
    "commodity_return_63d": 0.0,
    "rsp_spy_relative_63d": 0.0,
    "qqq_spy_relative_63d": 0.0,
    "hyg_tlt_relative_63d": 0.0,
    "shy_spy_relative_63d": 0.0,
    # sector breadth (Step 89) + credit proxy (Step 93) — neutral by default.
    "cyclical_vs_defensive_63d": 0.0,
    "sector_breadth_positive_63d": 0.5,
    "tech_vs_market_63d": 0.0,
    "energy_commodity_confirmation": 0.0,
    "sector_dispersion_63d": 0.04,
    "hyg_drawdown": -0.02,
    "hyg_tlt_relative_126d": 0.0,
    "hyg_vs_shy_relative": 0.0,
}

# Per-scenario overrides on the baseline.
_OVERRIDES: Dict[str, Dict[str, object]] = {
    "growth_risk_on": {
        "vix_level": 12.0, "hy_oas_level": 250.0, "hy_oas_change_20d": -10.0,
        "qqq_spy_relative_63d": 0.02, "hyg_tlt_relative_63d": 0.03,
        "spy_return_63d": 0.04, "qqq_return_63d": 0.08,
    },
    "broadening_cyclical": {
        "spy_return_63d": 0.04, "rsp_spy_relative_63d": 0.03,
        "qqq_spy_relative_63d": -0.02, "vix_level": 16.0,
    },
    "inflation_commodity": {
        "breakeven_5y_change_63d": 0.30, "commodity_return_63d": 0.10,
        "dgs10_change_20d": 0.30, "breakeven_5y": 2.8, "vix_level": 17.0,
    },
    "rates_stress": {
        "dgs10_change_20d": 0.8, "dgs10_level": 4.8, "vix_level": 22.0,
        "hy_oas_change_20d": 20.0, "yield_curve_10y_2y": 0.0,
    },
    "credit_stress": {
        "hy_oas_change_20d": 150.0, "hy_oas_level": 600.0, "ig_oas_change_20d": 30.0,
        "financial_conditions_nfci": 0.8, "vix_level": 28.0, "shy_spy_relative_63d": 0.02,
    },
    "liquidity_stress": {
        "net_liquidity_change_4w": -300000.0, "sofr_level": 5.4,
        "financial_conditions_nfci": 0.5, "hy_oas_change_20d": 40.0, "vix_level": 24.0,
    },
    "volatility_shock": {
        "vix_level": 35.0, "vix_change_20d": 15.0, "vix_term_structure_slope": -0.10,
        "spy_return_63d": -0.05, "hyg_tlt_relative_63d": -0.02, "shy_spy_relative_63d": 0.03,
        "hy_oas_change_20d": 30.0,
    },
    "recession": {
        "spy_price_above_sma200": False, "qqq_price_above_sma200": False,
        "yield_curve_10y_2y": -0.30, "dgs10_level": 3.8, "hy_oas_level": 480.0,
        "hy_oas_change_20d": 60.0, "shy_spy_relative_63d": 0.04,
        "spy_return_63d": -0.08, "qqq_return_63d": -0.10, "vix_level": 25.0,
    },
    "recovery": {
        "hy_oas_change_20d": -80.0, "hy_oas_level": 400.0, "spy_return_63d": 0.06,
        "rsp_spy_relative_63d": 0.02, "yield_curve_10y_2y": 0.4, "dgs10_level": 4.2,
        "vix_level": 18.0,
    },
    "early_cycle_reflation": {
        "spy_return_63d": 0.05, "qqq_return_63d": 0.06, "rsp_spy_relative_63d": 0.02,
        "cyclical_vs_defensive_63d": 0.04, "energy_commodity_confirmation": 1.0,
        "dgs10_change_20d": 0.20, "dgs10_level": 2.0, "yield_curve_10y_2y": 0.9,
        "vix_level": 18.0, "vix_change_20d": -1.0, "hyg_drawdown": -0.02,
        "hyg_tlt_relative_63d": 0.02,
    },
    "sideways_choppy": {},  # baseline only
    "bubble_euphoria": {
        "qqq_return_63d": 0.28, "qqq_spy_relative_63d": 0.08,
        "rsp_spy_relative_63d": -0.03, "vix_level": 12.0,
        "hy_oas_level": 250.0, "hy_oas_change_20d": -5.0, "spy_return_63d": 0.10,
    },
    "deleveraging": {
        "spy_price_above_sma200": False, "qqq_price_above_sma200": False,
        "qqq_return_63d": -0.22, "hy_oas_change_20d": 70.0, "hy_oas_level": 420.0,
        "vix_term_structure_slope": 0.02, "vix_level": 26.0, "vix_change_20d": 9.0,
        "hyg_tlt_relative_63d": -0.04, "spy_return_63d": -0.12, "yield_curve_10y_2y": 0.1,
    },
}

# scenario -> expected primary regime
SCENARIO_EXPECTED: Dict[str, str] = {name: name for name in _OVERRIDES}
SCENARIO_EXPECTED["unknown_missing_features"] = "unknown"

# unknown scenario: only a couple of features present (too few to classify).
_UNKNOWN_PRESENT = {"spy_return_63d": 0.0, "vix_level": 18.0}


def all_scenarios() -> List[str]:
    return list(SCENARIO_EXPECTED.keys())


def expected_regime(scenario_name: str) -> str:
    try:
        return SCENARIO_EXPECTED[scenario_name]
    except KeyError:
        raise KeyError(f"unknown scenario: {scenario_name!r}")


def _value_for(feature_id: str, raw, asof_date: str) -> FeatureValue:
    # Catalogue feature -> use its declared type/version; supporting features
    # (sector breadth / credit proxy, not in the Step-48 catalogue) fall back to float.
    try:
        defn = get_feature_definition(feature_id)
        output_type, version = defn.output_type, defn.version
    except KeyError:
        output_type, version = ("bool" if isinstance(raw, bool) else "float"), "0.1.0"
    return make_feature_value(
        feature_id=feature_id,
        value=raw,
        value_type=output_type,
        asof_date=asof_date,
        feature_version=version,
    )


def scenario_feature_values(
    scenario_name: str, asof_date: str = "2026-01-15"
) -> List[FeatureValue]:
    """Build the synthetic FeatureValue list for a scenario.

    Raises ``KeyError`` for an unknown scenario name.
    """
    if scenario_name == "unknown_missing_features":
        fmap = dict(_UNKNOWN_PRESENT)
    elif scenario_name in _OVERRIDES:
        fmap = dict(_BASELINE)
        fmap.update(_OVERRIDES[scenario_name])
    else:
        raise KeyError(f"unknown scenario: {scenario_name!r}")
    return [_value_for(fid, raw, asof_date) for fid, raw in fmap.items()]
