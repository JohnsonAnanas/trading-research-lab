"""Canonical feature units + conversion (Step 79).

Single source of truth for each feature's **canonical unit**, and the conversion
from its **source unit** to canonical. This fixes the Step-77 bug where the regime
monitor's credit rules are written in **basis points** while ALFRED OAS data is in
**percent** (HY OAS 2.76 % = 276 bps).

**Decision:** OAS features are canonical **bps**; the monitor's bps thresholds are
LEFT UNCHANGED (no threshold tuning — Step 79 is a unit correction only). Source
OAS data (percent) is converted ×100 to bps at feature emission. All other
features are already in their canonical unit (identity conversion).
"""
from __future__ import annotations

from typing import Optional

#: feature_id -> canonical unit (documentation + audit).
CANONICAL_UNITS = {
    # credit (ALFRED OAS): canonical = basis points (source = percent)
    "hy_oas_level": "bps",
    "hy_oas_change_20d": "bps",
    "ig_oas_change_20d": "bps",
    # rates
    "dgs10_level": "percent",
    "dgs2_level": "percent",
    "yield_curve_10y_2y": "percentage_points",
    "dgs10_change_20d": "percentage_points",
    "sofr_level": "percent",
    # vol
    "vix_level": "index_points",
    "vix_change_20d": "index_points",
    "vix_term_structure_slope": "ratio",
    # liquidity / conditions / inflation
    "net_liquidity_walcl_rrp_tga": "usd_millions",
    "net_liquidity_change_4w": "usd_millions",
    "financial_conditions_nfci": "index",
    "breakeven_5y": "percent",
    "breakeven_5y_change_63d": "percentage_points",
    # price/cross-asset
    "spy_return_63d": "log_return",
    "qqq_return_63d": "log_return",
    "commodity_return_63d": "log_return",
    "qqq_spy_relative_63d": "log_return_diff",
    "rsp_spy_relative_63d": "log_return_diff",
    "hyg_tlt_relative_63d": "log_return_diff",
    "shy_spy_relative_63d": "log_return_diff",
    "spy_price_above_sma200": "bool",
    "qqq_price_above_sma200": "bool",
}

#: feature_id -> declared source unit (what the raw lake value is in).
SOURCE_UNITS = {
    "hy_oas_level": "percent",
    "hy_oas_change_20d": "percentage_points",
    "ig_oas_change_20d": "percentage_points",
}

#: OAS features whose source (percent / pp) must be ×100 to reach canonical bps.
OAS_PERCENT_TO_BPS = frozenset({"hy_oas_level", "hy_oas_change_20d", "ig_oas_change_20d"})
PERCENT_TO_BPS = 100.0


def to_canonical(feature_id: str, value):
    """Convert a raw (source-unit) feature value to its canonical unit.

    OAS (percent / pp) -> bps (×100). Everything else is identity. ``None`` and
    booleans pass through unchanged.
    """
    if value is None or isinstance(value, bool):
        return value
    if feature_id in OAS_PERCENT_TO_BPS:
        return value * PERCENT_TO_BPS
    return value


def canonical_unit(feature_id: str) -> Optional[str]:
    return CANONICAL_UNITS.get(feature_id)
