"""H09 formal pre-registered specification (Step 125).

H09 — "narrow tech leadership + weak breadth = crowding, not a broad bull". This
freezes the EXACT state definition, the test horizon, and what would KILL H09, all
**before any result**. The predicate returns active/inactive per day; it computes
**no returns**.
"""
from __future__ import annotations

from typing import Dict, Optional, Tuple

# Frozen thresholds (pre-registered; do NOT tune after results).
TECH_MIN = 0.05        # tech_vs_market_63d > 0.05 (tech clearly leading)
BREADTH_MAX = 0.50     # sector_breadth_positive_63d < 0.50 (most sectors NOT participating)
DISPERSION_MAX = 0.12  # sector_dispersion_63d <= 0.12 (crowding, not a dispersion/chaos blowout)

#: Stress regimes are excluded — H09 is about narrow ADVANCES, not breakdowns.
EXCLUDED_REGIMES: Tuple[str, ...] = (
    "volatility_shock", "recession", "credit_stress", "deleveraging", "liquidity_stress",
)

#: Test horizon, declared before result (used only at the Step-131 test, not here).
HORIZON_TRADING_DAYS = 21

REQUIRED_FEATURES: Tuple[str, ...] = (
    "tech_vs_market_63d", "sector_breadth_positive_63d", "sector_dispersion_63d",
)

#: Conditions that would falsify/kill H09 (checked at test time).
KILL_CONDITIONS = (
    "H09-active days occur on < 0.5% of the sample (too rare to test)",
    "H09-active state is indistinguishable from growth_risk_on (no added information)",
    "at the test, H09-active periods show NO different forward behaviour vs the frozen benchmarks "
    "(net of costs, on the OOS holdout, deflated)",
)


def h09_active(feature_map: Dict, primary_regime: Optional[str]) -> bool:
    """True iff the pre-registered H09 crowding state holds for this day. No returns."""
    if primary_regime in EXCLUDED_REGIMES:
        return False
    tech = feature_map.get("tech_vs_market_63d")
    breadth = feature_map.get("sector_breadth_positive_63d")
    disp = feature_map.get("sector_dispersion_63d")
    if tech is None or breadth is None or disp is None:
        return False
    return tech > TECH_MIN and breadth < BREADTH_MAX and disp <= DISPERSION_MAX


def describe() -> dict:
    return {
        "hypothesis": "H09", "tech_min": TECH_MIN, "breadth_max": BREADTH_MAX,
        "dispersion_max": DISPERSION_MAX, "excluded_regimes": list(EXCLUDED_REGIMES),
        "horizon_trading_days": HORIZON_TRADING_DAYS, "required_features": list(REQUIRED_FEATURES),
        "kill_conditions": list(KILL_CONDITIONS), "frozen": True, "is_trade_signal": False,
    }
