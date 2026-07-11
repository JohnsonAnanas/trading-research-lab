"""Market Regime Monitor v0 — synthetic-only, rule-based (Step 49, stdlib only).

Classifies a set of (synthetic) feature values into a market regime using
**simple, transparent, illustrative** rules. Thresholds are **NOT calibrated** and
there is **no optimisation**. The output is a research/observation object and is
**never** a trading signal — ``is_trade_signal`` is always False, and the monitor
never claims to describe the real current market.

Design:
- each active regime has ONE *signature* predicate (weight 3) plus a couple of
  *supporting* predicates (weight 1). A regime is selected only if its signature
  fires (score >= 3); otherwise the monitor reports ``sideways_choppy`` (no
  directional signal) or ``unknown`` (too few inputs).
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from .regime_states import (
    ACTIVE_REGIMES,
    NO_CLEAR_SIGNAL,
    RegimeClassification,
    SIDEWAYS_CHOPPY,
    UNKNOWN,
    get_regime_state,
)

NOT_A_TRADING_SIGNAL = (
    "This is a market-regime observation for research only — NOT a trading signal "
    "(is_trade_signal=False)."
)

#: Minimum required features that must be present to attempt a classification.
MIN_REQUIRED_PRESENT = 10
#: Signature weight — a regime is only selected when its signature fires.
ACTIVE_THRESHOLD = 3

#: Features the monitor reads (union of all rule inputs).
REQUIRED_FEATURES: Tuple[str, ...] = (
    "spy_price_above_sma200", "qqq_price_above_sma200", "spy_return_63d",
    "qqq_return_63d", "vix_level", "vix_change_20d", "vix_term_structure_slope",
    "hy_oas_level", "hy_oas_change_20d", "ig_oas_change_20d", "yield_curve_10y_2y",
    "dgs10_change_20d", "dgs10_level", "net_liquidity_change_4w", "sofr_level",
    "financial_conditions_nfci", "breakeven_5y", "breakeven_5y_change_63d",
    "commodity_return_63d", "rsp_spy_relative_63d", "qqq_spy_relative_63d",
    "hyg_tlt_relative_63d", "shy_spy_relative_63d",
)


# --- None-safe comparators -------------------------------------------------- #
def _t(v) -> bool:
    return v is True


def _f(v) -> bool:
    return v is False


def _lt(v, x) -> bool:
    return v is not None and v < x


def _le(v, x) -> bool:
    return v is not None and v <= x


def _gt(v, x) -> bool:
    return v is not None and v > x


def _ge(v, x) -> bool:
    return v is not None and v >= x


def _btw(v, a, b) -> bool:
    return v is not None and a <= v <= b


def _abslt(v, x) -> bool:
    return v is not None and abs(v) < x


def _g(fm, k):
    return fm.get(k)


# --- rules: signature (weight 3) + supports (weight 1 each) ------------------ #
# Each entry: (signature_fn, signature_evidence, [(support_fn, evidence), ...])
_RULES = {
    "growth_risk_on": (
        # Step 86: vol BAND (VIX < 20, calm-to-moderate) instead of a rigid VIX < 15
        # (distribution-justified: VIX<15 covered only ~17% of days, p50~19).
        lambda fm: (
            _t(_g(fm, "spy_price_above_sma200")) and _t(_g(fm, "qqq_price_above_sma200"))
            and _lt(_g(fm, "vix_level"), 20) and _lt(_g(fm, "hy_oas_level"), 300)
            and _le(_g(fm, "hy_oas_change_20d"), 0) and _gt(_g(fm, "qqq_spy_relative_63d"), 0)
            and _lt(_g(fm, "qqq_return_63d"), 0.15)
        ),
        "calm uptrend: both indices > SMA200, VIX in calm-moderate band (<20), tight credit, growth leading",
        [
            (lambda fm: _gt(_g(fm, "hyg_tlt_relative_63d"), 0), "risk appetite positive (HYG>TLT)"),
            (lambda fm: _gt(_g(fm, "spy_return_63d"), 0), "SPY 63d return positive"),
            (lambda fm: _gt(_g(fm, "tech_vs_market_63d"), 0), "tech leading the market (breadth)"),
        ],
    ),
    "broadening_cyclical": (
        # Step 91: fire on equal-weight leadership OR a breadth-confirmed cyclical
        # tilt (cyclicals beating defensives + most sectors positive). The breadth
        # branch is None-safe, so synthetic scenarios (no sector data) are unaffected.
        lambda fm: (
            _t(_g(fm, "spy_price_above_sma200")) and _lt(_g(fm, "qqq_spy_relative_63d"), 0) and (
                _gt(_g(fm, "rsp_spy_relative_63d"), 0.02)
                or (_gt(_g(fm, "cyclical_vs_defensive_63d"), 0.03)
                    and _gt(_g(fm, "sector_breadth_positive_63d"), 0.6))
            )
        ),
        "broadening: equal-weight or breadth-confirmed cyclical leadership while growth lags, uptrend intact",
        [
            (lambda fm: _gt(_g(fm, "spy_return_63d"), 0), "uptrend intact"),
            (lambda fm: _gt(_g(fm, "rsp_spy_relative_63d"), 0), "equal-weight leadership"),
            (lambda fm: _gt(_g(fm, "cyclical_vs_defensive_63d"), 0), "cyclicals leading defensives (breadth)"),
        ],
    ),
    "inflation_commodity": (
        lambda fm: (
            _gt(_g(fm, "breakeven_5y_change_63d"), 0.15) and _gt(_g(fm, "commodity_return_63d"), 0.05)
        ),
        "rising breakevens with commodity strength",
        [
            (lambda fm: _gt(_g(fm, "dgs10_change_20d"), 0), "nominal rates rising"),
            (lambda fm: _gt(_g(fm, "breakeven_5y"), 2.5), "breakeven level elevated"),
            (lambda fm: _gt(_g(fm, "energy_commodity_confirmation"), 0), "energy/commodity confirm (breadth)"),
        ],
    ),
    "rates_stress": (
        # Step 86: capture EITHER a fast 20d move (>0.35pp ~ p85) OR a PERSISTENT
        # drift over ~63d (>0.6pp) — 2022 rose gradually and never tripped the old
        # 0.5pp/20d gate. Distribution-justified, not performance-calibrated.
        lambda fm: (
            (_gt(_g(fm, "dgs10_change_20d"), 0.35) or _gt(_g(fm, "dgs10_change_63d"), 0.6))
            and _lt(_g(fm, "hy_oas_change_20d"), 50) and _lt(_g(fm, "vix_level"), 30)
        ),
        "rate rise (fast 20d OR persistent 63d drift) with credit still calm",
        [
            (lambda fm: _gt(_g(fm, "dgs10_level"), 4.5), "long rates elevated"),
            (lambda fm: _lt(_g(fm, "yield_curve_10y_2y"), 0.5), "curve flattening"),
        ],
    ),
    "credit_stress": (
        lambda fm: _gt(_g(fm, "hy_oas_change_20d"), 100),
        "HY OAS blowout (leading credit-stress signal)",
        [
            (lambda fm: _gt(_g(fm, "hy_oas_level"), 500), "HY OAS level wide"),
            (lambda fm: _gt(_g(fm, "ig_oas_change_20d"), 0), "IG spreads widening"),
            (lambda fm: _gt(_g(fm, "financial_conditions_nfci"), 0), "financial conditions tightening"),
        ],
    ),
    "liquidity_stress": (
        lambda fm: (
            _lt(_g(fm, "net_liquidity_change_4w"), -200000) and _lt(_g(fm, "hy_oas_change_20d"), 100)
        ),
        "net liquidity draining (WALCL-RRP-TGA falling)",
        [
            (lambda fm: _gt(_g(fm, "sofr_level"), 5.2), "funding rate elevated"),
            (lambda fm: _gt(_g(fm, "financial_conditions_nfci"), 0), "conditions tightening"),
        ],
    ),
    "volatility_shock": (
        lambda fm: _gt(_g(fm, "vix_level"), 30) and _lt(_g(fm, "vix_term_structure_slope"), 0),
        "VIX spike with inverted term structure (backwardation)",
        [
            (lambda fm: _gt(_g(fm, "vix_change_20d"), 5), "vol accelerating"),
            (lambda fm: _gt(_g(fm, "shy_spy_relative_63d"), 0), "flight to safety"),
        ],
    ),
    "recession": (
        lambda fm: _lt(_g(fm, "yield_curve_10y_2y"), -0.1) and _f(_g(fm, "spy_price_above_sma200")),
        "inverted curve with broad downtrend",
        [
            (lambda fm: _gt(_g(fm, "hy_oas_level"), 400), "credit stressed"),
            (lambda fm: _gt(_g(fm, "shy_spy_relative_63d"), 0), "defensive leadership"),
            (lambda fm: _lt(_g(fm, "cyclical_vs_defensive_63d"), 0), "defensives leading cyclicals (breadth)"),
        ],
    ),
    "recovery": (
        lambda fm: _lt(_g(fm, "hy_oas_change_20d"), -50) and _gt(_g(fm, "spy_return_63d"), 0),
        "credit healing with price recovering",
        [
            (lambda fm: _gt(_g(fm, "yield_curve_10y_2y"), 0), "curve steepening"),
            (lambda fm: _gt(_g(fm, "rsp_spy_relative_63d"), 0), "breadth improving"),
        ],
    ),
    "bubble_euphoria": (
        lambda fm: (
            _gt(_g(fm, "qqq_return_63d"), 0.20) and _gt(_g(fm, "qqq_spy_relative_63d"), 0.05)
            and _lt(_g(fm, "rsp_spy_relative_63d"), 0) and _lt(_g(fm, "vix_level"), 14)
        ),
        "narrow euphoric leadership with very low vol",
        [
            (lambda fm: _lt(_g(fm, "rsp_spy_relative_63d"), 0), "breadth narrowing"),
            (lambda fm: _gt(_g(fm, "spy_return_63d"), 0), "price extended"),
        ],
    ),
    "deleveraging": (
        lambda fm: (
            _f(_g(fm, "spy_price_above_sma200")) and _lt(_g(fm, "qqq_return_63d"), -0.15)
            and _btw(_g(fm, "hy_oas_change_20d"), 40, 100) and _ge(_g(fm, "vix_term_structure_slope"), 0)
        ),
        "leaders breaking with vol up and moderate credit widening (no backwardation)",
        [
            (lambda fm: _gt(_g(fm, "vix_change_20d"), 5), "vol rising"),
            (lambda fm: _lt(_g(fm, "hyg_tlt_relative_63d"), 0), "credit risk-off"),
        ],
    ),
    "early_cycle_reflation": (
        # Step 95: post-trough recovery — broad advance + cyclical/energy leadership +
        # rates rising from a LOW base + benign credit (via PROXY hyg_drawdown, so it
        # works pre-2023 where OAS does not exist) + moderate vol. Distinct from
        # inflation_commodity (no hard breakeven spike required) and growth_risk_on
        # (cyclical, not tech, leadership).
        lambda fm: (
            _t(_g(fm, "spy_price_above_sma200")) and _gt(_g(fm, "spy_return_63d"), 0)
            and _gt(_g(fm, "cyclical_vs_defensive_63d"), 0.02)
            and _gt(_g(fm, "dgs10_change_20d"), 0) and _lt(_g(fm, "dgs10_level"), 4.0)
            and _lt(_g(fm, "vix_level"), 22) and _gt(_g(fm, "hyg_drawdown"), -0.06)
        ),
        "early-cycle reflation: broad advance, cyclical leadership, rates rising from low base, "
        "benign credit (price proxy)",
        [
            (lambda fm: _gt(_g(fm, "energy_commodity_confirmation"), 0), "energy/materials confirming"),
            (lambda fm: _gt(_g(fm, "yield_curve_10y_2y"), 0), "curve positive/steepening"),
            (lambda fm: _lt(_g(fm, "vix_change_20d"), 0), "vol falling"),
        ],
    ),
}

# Max possible score per regime (3 signature + n supports).
_REGIME_MAX: Dict[str, int] = {r: 3 + len(_RULES[r][2]) for r in _RULES}

# --- taxonomy v1 (Step 85): TRUE sideways needs POSITIVE evidence ----------- #
# Flat 63d trend + balanced leadership + moderate vol band, and (if breadth is
# available) low sector dispersion. Otherwise the "no signature" case is reported
# as ``no_clear_signal`` (a confidence statement), NOT as sideways.
SIDEWAYS_MAX_ABS_TREND = 0.03      # |spy_return_63d| small
SIDEWAYS_MAX_ABS_LEADERSHIP = 0.02  # |qqq_spy_relative_63d| small
SIDEWAYS_VIX_BAND = (12.0, 28.0)   # moderate vol
SIDEWAYS_MAX_DISPERSION = 0.06     # if sector_dispersion_63d present, must be low


def _is_true_sideways(fm: Dict) -> Tuple[bool, List[str]]:
    """Positive-evidence test for a genuine range (not a fallback)."""
    spy = fm.get("spy_return_63d")
    lead = fm.get("qqq_spy_relative_63d")
    vix = fm.get("vix_level")
    disp = fm.get("sector_dispersion_63d")
    if not (_abslt(spy, SIDEWAYS_MAX_ABS_TREND) and _abslt(lead, SIDEWAYS_MAX_ABS_LEADERSHIP)
            and _btw(vix, *SIDEWAYS_VIX_BAND)):
        return False, []
    if disp is not None and disp >= SIDEWAYS_MAX_DISPERSION:
        return False, []  # high dispersion => not a calm range
    evidence = ["true range: flat 63d trend, balanced leadership, moderate vol"]
    if disp is not None:
        evidence.append("low sector dispersion confirms range")
    return True, evidence

# Transition-risk precursors (cf framework): each present-and-true adds risk.
_PRECURSORS = (
    ("hy_oas_change_20d", lambda v: _gt(v, 50)),
    ("vix_change_20d", lambda v: _gt(v, 5)),
    ("yield_curve_10y_2y", lambda v: _lt(v, 0)),
    ("net_liquidity_change_4w", lambda v: _lt(v, 0)),
    ("vix_term_structure_slope", lambda v: _lt(v, 0)),
)


class MarketRegimeMonitor:
    """Rule-based, read-only regime classifier over synthetic feature values."""

    def required_features(self) -> List[str]:
        return list(REQUIRED_FEATURES)

    def score_regimes(self, feature_map: Dict) -> Dict[str, Tuple[int, List[str]]]:
        """Return {regime: (score, evidence)} for every active regime."""
        out: Dict[str, Tuple[int, List[str]]] = {}
        for regime in ACTIVE_REGIMES:
            sig_fn, sig_evidence, supports = _RULES[regime]
            score = 0
            evidence: List[str] = []
            if sig_fn(feature_map):
                score += ACTIVE_THRESHOLD
                evidence.append(sig_evidence)
            for fn, ev in supports:
                if fn(feature_map):
                    score += 1
                    evidence.append(ev)
            out[regime] = (score, evidence)
        return out

    def detect_transition_risk(self, feature_map: Dict) -> float:
        """0..1 share of precursor conditions currently met (missing => not counted)."""
        hits = 0
        for key, pred in _PRECURSORS:
            if feature_map.get(key) is not None and pred(feature_map.get(key)):
                hits += 1
        return round(hits / len(_PRECURSORS), 3)

    def classify(self, feature_values, asof_date: str) -> RegimeClassification:
        feature_map = {v.feature_id: v.value for v in feature_values}
        present = set(feature_map)
        required = set(REQUIRED_FEATURES)
        missing = sorted(required - present)
        warnings = [NOT_A_TRADING_SIGNAL]
        transition_risk = self.detect_transition_risk(feature_map)

        if len(required & present) < MIN_REQUIRED_PRESENT:
            warnings.append(
                f"only {len(required & present)} required features present "
                f"(<{MIN_REQUIRED_PRESENT}) — abstaining"
            )
            return RegimeClassification(
                asof_date=asof_date, primary_regime=UNKNOWN, secondary_regimes=[],
                confidence=0.15, severity=get_regime_state(UNKNOWN).severity_default,
                transition_risk=transition_risk, evidence=[], contradictions=[],
                missing_features=missing, warnings=warnings,
            )

        scores = self.score_regimes(feature_map)
        best = max(scores, key=lambda r: scores[r][0])
        best_score, best_evidence = scores[best]

        if best_score >= ACTIVE_THRESHOLD:
            primary = best
            evidence = best_evidence
            confidence = round(min(1.0, best_score / _REGIME_MAX[best]), 3)
        else:
            # Taxonomy v1: separate a TRUE range (positive evidence) from the
            # "no signature" fallback (no_clear_signal — a confidence statement).
            is_sideways, sideways_evidence = _is_true_sideways(feature_map)
            if is_sideways:
                primary = SIDEWAYS_CHOPPY
                evidence = sideways_evidence
                confidence = round(max(0.3, 0.5 - 0.03 * len(missing)), 3)
            else:
                primary = NO_CLEAR_SIGNAL
                evidence = ["no regime signature matched and no positive range evidence; "
                            "the monitor does not know (NOT a regime, NOT actionable)"]
                confidence = round(max(0.1, 0.3 - 0.02 * len(missing)), 3)

        secondary = sorted(
            (r for r in scores if r != primary and scores[r][0] >= ACTIVE_THRESHOLD),
            key=lambda r: -scores[r][0],
        )
        contradictions = [
            f"competing signal: {r} (score {scores[r][0]})" for r in secondary
        ]
        if missing:
            warnings.append(f"{len(missing)} required feature(s) missing")

        return RegimeClassification(
            asof_date=asof_date, primary_regime=primary, secondary_regimes=secondary,
            confidence=confidence, severity=get_regime_state(primary).severity_default,
            transition_risk=transition_risk, evidence=evidence,
            contradictions=contradictions, missing_features=missing, warnings=warnings,
        )

    def explain(self, classification: RegimeClassification) -> str:
        c = classification
        lines = [
            f"asof {c.asof_date}: primary regime = {c.primary_regime} "
            f"(confidence {c.confidence}, severity {c.severity}, "
            f"transition_risk {c.transition_risk}).",
        ]
        if c.secondary_regimes:
            lines.append("secondary: " + ", ".join(c.secondary_regimes))
        if c.evidence:
            lines.append("evidence: " + "; ".join(c.evidence))
        if c.contradictions:
            lines.append("contradictions: " + "; ".join(c.contradictions))
        if c.missing_features:
            lines.append(f"missing features: {len(c.missing_features)}")
        lines.append(NOT_A_TRADING_SIGNAL)
        lines.append(
            "It describes synthetic/illustrative inputs only and makes no claim about "
            "the real current market."
        )
        return "\n".join(lines)
