"""H09 OOS conditional-forward measurement (Step 131.B/C).

Computes **strictly forward** 21-session returns conditional on the H09 state vs
unconditional benchmark forwards, net of a conservative cost. Used ONLY by the
GO-gated H09 OOS backtest. Forward returns are computed here (this is the
authorized test) but the output is a research measurement, never a trade signal.
No retuning, no optimisation, single horizon.
"""
from __future__ import annotations

import math
from statistics import mean, median, pstdev
from typing import Dict, List, Optional


def forward_log_return(dates: List[str], values: List[float], decision_date: str,
                       horizon: int) -> Optional[float]:
    """Log return entered the FIRST session strictly AFTER ``decision_date``, held ``horizon``
    sessions. None if insufficient future data. No same-day / no-lookahead by construction."""
    entry = None
    for i, d in enumerate(dates):
        if d > decision_date:
            entry = i
            break
    if entry is None or entry + horizon >= len(values):
        return None
    a, b = values[entry + horizon], values[entry]
    if a <= 0 or b <= 0:
        return None
    return math.log(a / b)


def _stats(xs: List[float]) -> dict:
    if not xs:
        return {"n": 0, "mean": None, "stdev": None, "median": None, "sharpe": None}
    sd = pstdev(xs) if len(xs) > 1 else 0.0
    return {"n": len(xs), "mean": round(mean(xs), 6), "stdev": round(sd, 6),
            "median": round(median(xs), 6),
            "sharpe": round(mean(xs) / sd, 4) if sd > 0 else None}


def conditional_forward_stats(
    active_dates: List[str], all_oos_dates: List[str], price_dates: List[str],
    price_values: List[float], horizon: int, roundtrip_cost: float,
) -> dict:
    """Conditional (H09-active) vs unconditional forward stats for one instrument.

    ``roundtrip_cost`` (in return units, e.g. 0.0008 for 8 bps) is subtracted from each
    active-conditional forward (the conditional exposure must be traded; buy-hold is not).
    """
    active_fwd = []
    for d in active_dates:
        r = forward_log_return(price_dates, price_values, d, horizon)
        if r is not None:
            active_fwd.append(r - roundtrip_cost)        # net of cost
    uncond_fwd = [r for d in all_oos_dates
                  if (r := forward_log_return(price_dates, price_values, d, horizon)) is not None]
    a, u = _stats(active_fwd), _stats(uncond_fwd)
    excess = round(a["mean"] - u["mean"], 6) if (a["mean"] is not None and u["mean"] is not None) else None
    # hit rate: share of active days whose forward is BELOW the unconditional median
    # (crowding => broad market weaker than usual afterwards)
    below = None
    if active_fwd and u["median"] is not None:
        below = round(sum(1 for r in active_fwd if r < u["median"]) / len(active_fwd), 3)
    return {
        "active_net": a, "unconditional": u, "excess_active_minus_uncond": excess,
        "hit_rate_below_uncond_median": below, "roundtrip_cost": roundtrip_cost,
    }
