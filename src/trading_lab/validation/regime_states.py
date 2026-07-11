"""Market regime states + classification shape (Step 49, stdlib only).

Declarative catalogue of the 12 regimes (+ ``unknown``) from
``studies/09_master_research_blueprint/market_regime_framework.md`` and the
``RegimeClassification`` record the monitor emits. **Descriptive only** — these
thresholds (in ``regime_monitor.py``) are *illustrative, not calibrated*, and the
classification is a research/observation object, never a trading signal
(``is_trade_signal`` is always False).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

# Regime ids
GROWTH_RISK_ON = "growth_risk_on"
BROADENING_CYCLICAL = "broadening_cyclical"
INFLATION_COMMODITY = "inflation_commodity"
RATES_STRESS = "rates_stress"
CREDIT_STRESS = "credit_stress"
LIQUIDITY_STRESS = "liquidity_stress"
VOLATILITY_SHOCK = "volatility_shock"
RECESSION = "recession"
RECOVERY = "recovery"
SIDEWAYS_CHOPPY = "sideways_choppy"
BUBBLE_EUPHORIA = "bubble_euphoria"
DELEVERAGING = "deleveraging"
EARLY_CYCLE_REFLATION = "early_cycle_reflation"
NO_CLEAR_SIGNAL = "no_clear_signal"
UNKNOWN = "unknown"

#: All regimes, including the two non-directional states.
#: Taxonomy v1 (Step 85) separates ``no_clear_signal`` (no signature matched — a
#: confidence statement, NOT a market regime) from ``sideways_choppy`` (a TRUE
#: low-trend range, selected only on positive evidence) and ``unknown`` (too few
#: inputs to even attempt a classification).
ALL_REGIMES: Tuple[str, ...] = (
    GROWTH_RISK_ON, BROADENING_CYCLICAL, INFLATION_COMMODITY, RATES_STRESS,
    CREDIT_STRESS, LIQUIDITY_STRESS, VOLATILITY_SHOCK, RECESSION, RECOVERY,
    SIDEWAYS_CHOPPY, BUBBLE_EUPHORIA, DELEVERAGING, EARLY_CYCLE_REFLATION,
    NO_CLEAR_SIGNAL, UNKNOWN,
)

#: The regimes the monitor actively scores (sideways = fallback, unknown = low-info).
ACTIVE_REGIMES: Tuple[str, ...] = (
    GROWTH_RISK_ON, BROADENING_CYCLICAL, INFLATION_COMMODITY, RATES_STRESS,
    CREDIT_STRESS, LIQUIDITY_STRESS, VOLATILITY_SHOCK, RECESSION, RECOVERY,
    BUBBLE_EUPHORIA, DELEVERAGING, EARLY_CYCLE_REFLATION,
)

SEVERITY_LEVELS = ("none", "low", "medium", "high")


@dataclass(frozen=True)
class RegimeState:
    regime: str
    severity_default: str
    core_features: Tuple[str, ...]
    typical_causes: str
    transition_indicators: str
    false_signal_risk: str
    notes: str


_STATES: Tuple[RegimeState, ...] = (
    RegimeState(
        GROWTH_RISK_ON, "low",
        ("spy_price_above_sma200", "qqq_price_above_sma200", "vix_level",
         "hy_oas_level", "qqq_spy_relative_63d"),
        "solid growth, contained inflation, ample liquidity",
        "leadership fading, VIX rising, HY OAS widening",
        "low", "complacency / stretched valuations are the trap",
    ),
    RegimeState(
        BROADENING_CYCLICAL, "low",
        ("rsp_spy_relative_63d", "qqq_spy_relative_63d", "spy_price_above_sma200"),
        "recovery broadens to cyclicals/value",
        "growth->value rotation, breadth widening",
        "high", "leadership is lagging and noisy at inflections (legacy lesson)",
    ),
    RegimeState(
        INFLATION_COMMODITY, "medium",
        ("breakeven_5y_change_63d", "commodity_return_63d", "dgs10_change_20d"),
        "overheating, supply shocks, rising commodities",
        "breakevens up, commodities up, nominal rates up",
        "medium", "persistent vs transitory inflation is the trap",
    ),
    RegimeState(
        RATES_STRESS, "medium",
        ("dgs10_change_20d", "dgs10_level", "yield_curve_10y_2y"),
        "central-bank tightening, fast real-rate rise",
        "DGS10 rising fast, curve flattening, bond vol up",
        "medium", "equity duration is underestimated (2022)",
    ),
    RegimeState(
        CREDIT_STRESS, "high",
        ("hy_oas_change_20d", "hy_oas_level", "ig_oas_change_20d",
         "financial_conditions_nfci"),
        "default fear, tightening financial conditions",
        "HY OAS widening (leading), NFCI tightening",
        "medium", "credit marking lags fast stress",
    ),
    RegimeState(
        LIQUIDITY_STRESS, "high",
        ("net_liquidity_change_4w", "sofr_level", "financial_conditions_nfci"),
        "liquidity drains (funding, dollar squeeze, forced deleveraging)",
        "net liquidity falling, SOFR/funding up, USD up",
        "high", "correlations -> 1, diversification dies",
    ),
    RegimeState(
        VOLATILITY_SHOCK, "high",
        ("vix_level", "vix_term_structure_slope", "vix_change_20d"),
        "abrupt event, dealer de-hedging (short gamma), liquidation",
        "VIX spike, term structure inverted (backwardation)",
        "high", "selling vol at the worst moment is the trap",
    ),
    RegimeState(
        RECESSION, "high",
        ("yield_curve_10y_2y", "hy_oas_level", "spy_price_above_sma200",
         "shy_spy_relative_63d"),
        "activity contraction, rising unemployment",
        "curve inversion (long lead), HY OAS up, PMI<50",
        "high", "timing is hard (long, variable lead)",
    ),
    RegimeState(
        RECOVERY, "low",
        ("hy_oas_change_20d", "spy_return_63d", "yield_curve_10y_2y",
         "rsp_spy_relative_63d"),
        "central-bank easing, cycle trough passed",
        "curve bull-steepening, HY OAS falling, breadth rebounding",
        "medium", "false starts / bear-market rallies are the trap",
    ),
    RegimeState(
        SIDEWAYS_CHOPPY, "low",
        ("spy_return_63d", "vix_level", "qqq_spy_relative_63d", "sector_dispersion_63d"),
        "no clear macro trend, genuine supply/demand balance (range)",
        "range, average vol, balanced leadership, low sector dispersion",
        "high", "v1: TRUE range — selected only on positive evidence (flat trend, "
        "balanced leadership, moderate vol), NOT a fallback",
    ),
    RegimeState(
        BUBBLE_EUPHORIA, "medium",
        ("qqq_return_63d", "qqq_spy_relative_63d", "rsp_spy_relative_63d",
         "vix_level"),
        "reflexivity, FOMO, leverage, narratives",
        "narrowing breadth, extreme valuations, passive flows",
        "high", "stay solvent longer than the market stays irrational",
    ),
    RegimeState(
        DELEVERAGING, "high",
        ("spy_price_above_sma200", "qqq_return_63d", "hy_oas_change_20d",
         "vix_change_20d"),
        "bubble burst, margin calls, forced selling",
        "leaders breaking, vol up, credit widening",
        "high", "catching a falling knife is the trap",
    ),
    RegimeState(
        EARLY_CYCLE_REFLATION, "low",
        ("cyclical_vs_defensive_63d", "dgs10_change_20d", "dgs10_level", "hyg_drawdown",
         "spy_return_63d"),
        "post-trough recovery: broad advance, cyclical/energy leadership, rates rising from a low "
        "base, benign credit (proxy), moderate/falling vol",
        "rates rising from low base, cyclicals leading, credit healing (HYG near highs)",
        "medium", "distinct from inflation_commodity (harder inflation), growth_risk_on (tech "
        "leadership) and broadening_cyclical (rotation without a rates/reflation story)",
    ),
    RegimeState(
        NO_CLEAR_SIGNAL, "none",
        (),
        "enough inputs present, but no regime signature matched and not a true range",
        "n/a — a confidence statement, not a market state",
        "n/a", "v1: explicit fallback (was lumped into sideways_choppy); NOT actionable, "
        "NOT a regime — means 'the monitor does not know'",
    ),
    RegimeState(
        UNKNOWN, "none",
        (),
        "insufficient or stale inputs",
        "n/a — too few features to classify",
        "n/a", "monitor abstains rather than guess",
    ),
)

_BY_ID = {s.regime: s for s in _STATES}


def all_regime_states() -> Tuple[RegimeState, ...]:
    return _STATES


def get_regime_state(regime: str) -> RegimeState:
    try:
        return _BY_ID[regime]
    except KeyError:
        raise KeyError(f"unknown regime: {regime!r}")


@dataclass
class RegimeClassification:
    asof_date: str
    primary_regime: str
    secondary_regimes: List[str] = field(default_factory=list)
    confidence: float = 0.0
    severity: str = "none"
    transition_risk: float = 0.0
    evidence: List[str] = field(default_factory=list)
    contradictions: List[str] = field(default_factory=list)
    missing_features: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    #: Hard invariant: a regime read-out is NEVER a trading signal.
    is_trade_signal: bool = False
