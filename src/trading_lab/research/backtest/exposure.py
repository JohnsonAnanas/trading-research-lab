"""Hypothesis -> theoretical exposure abstraction (Step 126).

Maps the H09 state to a **theoretical research stance** for a FUTURE simulation —
explicitly NOT a capital allocation, NOT an order, NOT a live signal. There is no
weight, no size, no broker. ``is_trade_signal`` is always False.
"""
from __future__ import annotations

from dataclasses import dataclass

from .h09_spec import h09_active

#: stance labels are research descriptors, NOT instructions.
STANCE_ACTIVE = "h09_crowding_state_active"      # narrow-leadership caution state
STANCE_INACTIVE = "h09_inactive"                 # state not present


@dataclass(frozen=True)
class ExposureState:
    date: str
    is_active: bool
    stance: str
    #: hard invariants — this is a state label, never a trade.
    is_trade_signal: bool = False
    is_allocation: bool = False
    is_order: bool = False


def exposure_for_day(date_str: str, feature_map: dict, primary_regime) -> ExposureState:
    """Theoretical state mapping only (active vs inactive). No weights, no orders."""
    active = h09_active(feature_map, primary_regime)
    return ExposureState(
        date=date_str, is_active=active,
        stance=STANCE_ACTIVE if active else STANCE_INACTIVE,
    )
