"""Read-only regime timeline over the historical panel (Step 75).

Applies the v0 :class:`MarketRegimeMonitor` to each date of the Step-74 panel and
produces a regime label timeline, a regime distribution, and a regime→regime
transition matrix. **Read-only: NO PnL, NO forward returns, NO signal, NO
strategy, NO backtest.** Labels only.
"""
from __future__ import annotations

from collections import Counter
from types import SimpleNamespace
from typing import Dict, List

from .regime_monitor import MarketRegimeMonitor
from .regime_states import ALL_REGIMES


def build_regime_timeline(panel_rows: List[dict]) -> List[dict]:
    """One classification per date (labels/diagnostics only — never a signal)."""
    monitor = MarketRegimeMonitor()
    out: List[dict] = []
    for row in panel_rows:
        fvs = [SimpleNamespace(feature_id=k, value=v) for k, v in row.get("features", {}).items()]
        c = monitor.classify(fvs, row["date"])
        out.append({
            "date": row["date"],
            "primary_regime": c.primary_regime,
            "secondary_regimes": ";".join(c.secondary_regimes),
            "confidence": c.confidence,
            "severity": c.severity,
            "transition_risk": c.transition_risk,
            "n_evidence": len(c.evidence),
            "n_contradictions": len(c.contradictions),
            "n_missing_features": len(c.missing_features),
            "is_trade_signal": False,
        })
    return out


def regime_distribution(timeline: List[dict]) -> Dict[str, dict]:
    """Count + share of days per primary regime."""
    counts = Counter(t["primary_regime"] for t in timeline)
    total = len(timeline) or 1
    dist = {}
    for regime in ALL_REGIMES:
        n = counts.get(regime, 0)
        dist[regime] = {"days": n, "pct": round(100.0 * n / total, 2)}
    return dist


def transition_matrix(timeline: List[dict]) -> Dict[str, Dict[str, int]]:
    """Count regime[t-1] -> regime[t] transitions (day-over-day)."""
    mat: Dict[str, Dict[str, int]] = {r: {c: 0 for c in ALL_REGIMES} for r in ALL_REGIMES}
    for prev, cur in zip(timeline[:-1], timeline[1:]):
        mat[prev["primary_regime"]][cur["primary_regime"]] += 1
    return mat


def regime_changes(timeline: List[dict]) -> int:
    """Number of day-over-day primary-regime changes (whipsaw indicator)."""
    return sum(1 for a, b in zip(timeline[:-1], timeline[1:])
               if a["primary_regime"] != b["primary_regime"])
