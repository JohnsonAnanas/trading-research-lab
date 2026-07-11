"""Refutation protocol v0 + prioritization (Steps 104 & 109).

Kills (or defers) hypotheses BEFORE any backtest, using conceptual / data / PIT
criteria only — never performance. A hypothesis must survive this to reach
``RESEARCH_READY``. **No forward returns, no PnL, no signal.**

Tiers: ``KILL`` (conceptual death), ``NEEDS_DATA`` (data/rarity/PIT-coverage
blocker), ``WATCH`` (covered but not yet validatable), ``RESEARCH_READY`` (may be
experimented later — still not a strategy).
"""
from __future__ import annotations

from typing import Dict, List, Optional

from .hypothesis_ontology import EdgeHypothesis

KILL, NEEDS_DATA, WATCH, RESEARCH_READY = "KILL", "NEEDS_DATA", "WATCH", "RESEARCH_READY"

#: OAS PIT features have only ~3y history -> cannot be fully validated yet.
SHORT_HISTORY_FEATURES = frozenset({"hy_oas_level", "hy_oas_change_20d", "ig_oas_change_20d"})
RARITY_FLOOR_PCT = 0.5      # a referenced state rarer than this cannot be validated now
RESEARCH_FREQ_PCT = 1.0     # referenced states should be at least this frequent to be research-ready
OVERLAP_KILL = 0.9          # near-identical feature footprint = not distinct

#: Conceptual kills decided by human judgment (none of the v0 set are contradictory).
ECONOMIC_CONTRADICTIONS: frozenset = frozenset()


def evaluate_refutation(hyp: EdgeHypothesis, screening: dict) -> dict:
    """Apply the kill/defer criteria to one hypothesis given its screening record."""
    missing = screening["missing_features"]
    free_missing = [m for m in missing if m != "skew_25d_spx"]  # options feature is paid, not 'free missing'
    rarest = screening["rarest_regime_pct"]
    short_history = any(f in SHORT_HISTORY_FEATURES for f in hyp.feature_dependencies)

    criteria = {
        "economic_contradiction": hyp.hyp_id in ECONOMIC_CONTRADICTIONS,
        "tautology_risk": "tautolog" in (hyp.false_positive_risk or "").lower(),
        "not_distinct": screening["max_overlap_jaccard"] >= OVERLAP_KILL,
        "no_free_coverage": bool(free_missing),
        "paid_data_required": hyp.paid_data,
        "too_rare_to_validate": rarest is not None and rarest < RARITY_FLOOR_PCT,
        "short_history_only": short_history,
        "non_pit_core": hyp.pit_dependency == "labelled_non_pit_proxy",
    }
    # KILL only on conceptual death (contradiction / tautology). A shared feature
    # footprint (not_distinct) is a WATCH flag ("differentiate"), not a kill —
    # two claims can legitimately use the same inputs (e.g. vol persistence vs lead-lag).
    killed = criteria["economic_contradiction"] or criteria["tautology_risk"]
    reasons = [k for k, v in criteria.items() if v]
    return {"hyp_id": hyp.hyp_id, "criteria": criteria, "killed": killed, "flags": reasons}


def prioritize(hyps: List[EdgeHypothesis], screenings: List[dict]) -> List[dict]:
    """Assign a tier to each hypothesis; only RESEARCH_READY may advance later."""
    by_id = {s["hyp_id"]: s for s in screenings}
    out: List[dict] = []
    for h in hyps:
        s = by_id[h.hyp_id]
        ref = evaluate_refutation(h, s)
        rarest = s["rarest_regime_pct"]
        if ref["killed"]:
            tier, why = KILL, "conceptual: " + ", ".join(
                k for k in ("economic_contradiction", "tautology_risk") if ref["criteria"][k])
        elif ref["criteria"]["paid_data_required"] or ref["criteria"]["no_free_coverage"] \
                or ref["criteria"]["too_rare_to_validate"]:
            tier, why = NEEDS_DATA, "blocked: " + ", ".join(
                k for k in ("paid_data_required", "no_free_coverage", "too_rare_to_validate")
                if ref["criteria"][k])
        elif ref["criteria"]["short_history_only"]:
            tier, why = WATCH, "covered but OAS history too short (2023+) to validate now"
        elif ref["criteria"]["not_distinct"]:
            tier, why = WATCH, "shares feature footprint with another hypothesis; must be differentiated"
        elif (s["feature_coverage"] >= 1.0 and s["definition_stable"]
              and (rarest is None or rarest >= RESEARCH_FREQ_PCT)):
            tier, why = RESEARCH_READY, "fully covered, stable, adequately frequent, distinct"
        else:
            tier, why = WATCH, "covered but frequency/definition not yet strong enough"
        out.append({"hyp_id": h.hyp_id, "category": h.category, "tier": tier,
                    "justification": why, "flags": ref["flags"],
                    "feature_coverage": s["feature_coverage"], "rarest_regime_pct": rarest,
                    "max_overlap": s["max_overlap_jaccard"]})
    return out


def top_research_ready(priorities: List[dict], k: int = 5) -> List[dict]:
    """The (up to) k RESEARCH_READY hypotheses, ranked by coverage then frequency then distinctness."""
    rr = [p for p in priorities if p["tier"] == RESEARCH_READY]
    rr.sort(key=lambda p: (p["feature_coverage"],
                           p["rarest_regime_pct"] if p["rarest_regime_pct"] is not None else 100.0,
                           -p["max_overlap"]), reverse=True)
    return rr[:k]
