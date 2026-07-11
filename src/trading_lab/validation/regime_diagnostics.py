"""Read-only regime diagnostics: event validation + rule health (Steps 76-77).

Qualitative checks of the regime timeline against **pre-declared** historical
episodes, and threshold/rule health diagnostics. **No optimisation, no PnL, no
performance fitting, no signal/strategy/backtest.** Purely descriptive.
"""
from __future__ import annotations

from collections import Counter
from typing import Dict, List

#: Pre-declared episodes (decided BEFORE looking at results) + plausible regime families.
EVENT_WINDOWS = [
    {"name": "covid_crash_2020", "start": "2020-02-19", "end": "2020-03-23",
     "expected": ["volatility_shock", "deleveraging", "credit_stress", "liquidity_stress"]},
    {"name": "recovery_2020_2021", "start": "2020-04-01", "end": "2021-12-31",
     "expected": ["recovery", "growth_risk_on", "bubble_euphoria", "broadening_cyclical"]},
    {"name": "inflation_rates_shock_2022", "start": "2022-01-01", "end": "2022-10-31",
     "expected": ["rates_stress", "inflation_commodity", "deleveraging", "credit_stress"]},
    {"name": "banking_stress_2023", "start": "2023-03-08", "end": "2023-03-31",
     "expected": ["credit_stress", "volatility_shock", "liquidity_stress"]},
    {"name": "ai_growth_leadership_2023_2024", "start": "2023-06-01", "end": "2024-12-31",
     "expected": ["growth_risk_on", "bubble_euphoria", "broadening_cyclical"]},
    {"name": "recent_2025_2026", "start": "2025-01-01", "end": "2026-06-08",
     "expected": []},  # open — no pre-declared expectation
]


def event_window_check(timeline: List[dict], events: List[dict] = None) -> List[dict]:
    """For each pre-declared event window, summarise observed regimes (qualitative)."""
    events = events or EVENT_WINDOWS
    out: List[dict] = []
    for ev in events:
        win = [t for t in timeline if ev["start"] <= t["date"] <= ev["end"]]
        counts = Counter(t["primary_regime"] for t in win)
        ranked = [r for r, _ in counts.most_common()]
        dominant = ranked[0] if ranked else None
        top2 = set(ranked[:2])
        expected = set(ev["expected"])
        unknown_share = (counts.get("unknown", 0) / len(win)) if win else 0.0
        if not win:
            status = "no_data"
        elif unknown_share >= 0.5:
            status = "insufficient_data"
        elif not expected:
            status = "open_no_expectation"
        elif dominant in expected or (expected & top2):
            status = "plausible"
        else:
            status = "review"
        out.append({
            "name": ev["name"], "start": ev["start"], "end": ev["end"],
            "n_days": len(win), "dominant_regime": dominant,
            "top_regimes": ranked[:3], "expected": ev["expected"],
            "unknown_share": round(unknown_share, 3), "status": status,
            "distribution": dict(counts),
        })
    return out


def regime_rule_health(timeline: List[dict], all_regimes: List[str]) -> dict:
    """Diagnose threshold/rule health (frequency, never-triggered, confidence). No tuning."""
    n = len(timeline) or 1
    counts = Counter(t["primary_regime"] for t in timeline)
    per_regime = {}
    for r in all_regimes:
        c = counts.get(r, 0)
        per_regime[r] = {
            "days": c, "pct": round(100.0 * c / n, 2),
            "never_triggered": c == 0,
            "too_frequent": (100.0 * c / n) > 60.0,
        }
    low_conf = sum(1 for t in timeline if t["confidence"] < 0.6)
    unknown = counts.get("unknown", 0)
    sideways = counts.get("sideways_choppy", 0)
    changes = sum(1 for a, b in zip(timeline[:-1], timeline[1:])
                  if a["primary_regime"] != b["primary_regime"])
    flags = []
    never = [r for r, v in per_regime.items() if v["never_triggered"] and r != "unknown"]
    if never:
        flags.append(f"never_triggered: {sorted(never)} (thresholds may be too strict)")
    freq = [r for r, v in per_regime.items() if v["too_frequent"]]
    if freq:
        flags.append(f"too_frequent: {freq} (thresholds may be too permissive)")
    if low_conf / n > 0.5:
        flags.append("low_confidence on >50% of days")
    if unknown / n > 0.3:
        flags.append("unknown on >30% of days (missing inputs / history start)")
    return {
        "n_days": len(timeline), "per_regime": per_regime,
        "low_confidence_rate": round(100.0 * low_conf / n, 2),
        "unknown_rate": round(100.0 * unknown / n, 2),
        "sideways_rate": round(100.0 * sideways / n, 2),
        "regime_changes": changes,
        "regime_change_rate": round(100.0 * changes / n, 2),
        "flags": flags,
    }
