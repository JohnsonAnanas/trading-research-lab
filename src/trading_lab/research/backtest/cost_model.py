"""Cost model v0 (Step 121).

A simple, **conservative, non-optimised** trading-cost model in basis points for
liquid large-cap ETFs. Returns a cost (bps) for a given turnover; it does **not**
compute PnL or returns. Costs scale with turnover (the turnover penalty) and rise
under a stressed-liquidity assumption.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CostModelV0:
    """Per-rebalance cost in bps for liquid ETFs (no optimisation)."""

    fee_bps: float = 1.0            # commission/spread, liquid large-cap ETF
    slippage_bps: float = 3.0       # normal-liquidity slippage (1-5 bps band)
    stress_slippage_bps: float = 25.0  # stressed-liquidity caveat (wide)

    def cost_bps(self, turnover: float, stressed: bool = False) -> float:
        """Round-trip-agnostic cost in bps for a fractional ``turnover`` in [0, ...].

        ``turnover`` = fraction of the (theoretical) book traded this rebalance.
        Cost is linear in turnover (the turnover penalty); stressed uses the wide
        slippage. No PnL, no returns — a cost figure only.
        """
        if turnover < 0:
            raise ValueError("turnover must be >= 0")
        slip = self.stress_slippage_bps if stressed else self.slippage_bps
        return round((self.fee_bps + slip) * turnover, 6)

    def describe(self) -> dict:
        return {
            "fee_bps": self.fee_bps, "slippage_bps": self.slippage_bps,
            "stress_slippage_bps": self.stress_slippage_bps,
            "band": "liquid large-cap ETF 1-5 bps normal; stress caveat wide",
            "turnover_penalty": "cost is linear in turnover",
            "optimised": False, "is_trade_signal": False,
        }
