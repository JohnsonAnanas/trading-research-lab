"""First read-only market-regime snapshot (Step 71).

Runs the existing :class:`MarketRegimeMonitor` over a Step-70 feature panel — but
**only if the panel is not BLOCKED** (no audit FAIL). The output is an
**observation, never a trading signal**: ``is_trade_signal=False``, thresholds are
**illustrative / not calibrated**, and it never says buy/sell or recommends an
allocation. If critical features are missing the regime is ``unknown`` / low
confidence. No strategy, no backtest.

Takes the panel dict as an argument (no import of ``features``), so the
research/validation boundary stays clean.
"""
from __future__ import annotations

from types import SimpleNamespace
from typing import Optional

from .regime_monitor import NOT_A_TRADING_SIGNAL, MarketRegimeMonitor

BLOCKED_NO_SNAPSHOT = "BLOCKED_NO_SNAPSHOT"
THRESHOLDS_NOTE = (
    "Regime thresholds are ILLUSTRATIVE and NOT calibrated; this is a read-only "
    "market-state observation, not a trading signal and not an allocation recommendation."
)


def build_readonly_regime_snapshot(panel: dict, asof_date: Optional[str] = None) -> dict:
    """Build a read-only regime snapshot from a Step-70 panel. Never a trading signal."""
    base = {
        "step": "71",
        "is_trade_signal": False,
        "uses_strategy": False,
        "uses_backtest": False,
        "thresholds_illustrative": True,
        "not_a_trading_signal": NOT_A_TRADING_SIGNAL,
        "thresholds_note": THRESHOLDS_NOTE,
        "panel_status": panel.get("panel_status"),
    }

    if panel.get("panel_status") == "BLOCKED":
        base.update({
            "status": BLOCKED_NO_SNAPSHOT,
            "reason": "feature panel BLOCKED (an audit verdict is FAIL); monitor not run",
            "primary_regime": None,
        })
        return base

    feats = panel.get("features", {})
    fvs = [SimpleNamespace(feature_id=fid, value=info.get("value"))
           for fid, info in feats.items() if info.get("value") is not None]
    if asof_date is None:
        ref_dates = [info.get("reference_date") for info in feats.values() if info.get("reference_date")]
        asof_date = max(ref_dates) if ref_dates else "1970-01-01"

    monitor = MarketRegimeMonitor()
    c = monitor.classify(fvs, asof_date)
    # hard invariant
    if c.is_trade_signal:  # pragma: no cover — defensive
        raise AssertionError("regime classification must never be a trading signal")

    # aggregate data caveats from the panel
    caveats = sorted({cav for info in feats.values() for cav in info.get("caveats", [])})

    base.update({
        "status": "READ_ONLY_SNAPSHOT",
        "asof_date": c.asof_date,
        "primary_regime": c.primary_regime,
        "secondary_regimes": c.secondary_regimes,
        "confidence": c.confidence,
        "severity": c.severity,
        "transition_risk": c.transition_risk,
        "evidence": c.evidence,
        "contradictions": c.contradictions,
        "missing_features": c.missing_features,
        "data_caveats": caveats,
        "warnings": c.warnings,
        "explanation": monitor.explain(c),
    })
    return base
