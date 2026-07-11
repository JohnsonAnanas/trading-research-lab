"""Hypothesis screening — structural only, NO forward returns (Step 105).

Screens hypotheses on **structure**, never performance: feature coverage, how
often the referenced states occur (rarity), definition stability, pairwise overlap,
paid-data dependency, and lookahead risk. **Forbidden: forward returns, PnL,
Sharpe, CAGR.**
"""
from __future__ import annotations

from collections import Counter
from typing import Dict, List

from .hypothesis_ontology import EdgeHypothesis


def _regime_frequencies(timeline: List[dict]) -> Dict[str, float]:
    total = len(timeline) or 1
    counts = Counter(t["primary_regime"] for t in timeline)
    return {r: round(100.0 * n / total, 2) for r, n in counts.items()}


def _jaccard(a, b) -> float:
    sa, sb = set(a), set(b)
    if not sa and not sb:
        return 0.0
    return round(len(sa & sb) / len(sa | sb), 3)


def screen_hypotheses(
    hyps: List[EdgeHypothesis], timeline: List[dict], available_features,
) -> List[dict]:
    """Return one structural screening record per hypothesis (no returns)."""
    avail = set(available_features)
    freq = _regime_frequencies(timeline)

    out: List[dict] = []
    for h in hyps:
        deps = h.feature_dependencies
        missing = [d for d in deps if d not in avail]
        coverage = round((len(deps) - len(missing)) / len(deps), 3) if deps else 1.0
        regimes = {r: freq.get(r, 0.0) for r in h.screen_regimes}
        rarest = min(regimes.values()) if regimes else None

        # pairwise overlap (max Jaccard of feature deps with any other hypothesis)
        max_ov, max_ov_id = 0.0, None
        for other in hyps:
            if other.hyp_id == h.hyp_id:
                continue
            j = _jaccard(deps, other.feature_dependencies)
            if j > max_ov:
                max_ov, max_ov_id = j, other.hyp_id

        out.append({
            "hyp_id": h.hyp_id, "category": h.category,
            "feature_coverage": coverage, "missing_features": missing,
            "referenced_regime_freq_pct": regimes, "rarest_regime_pct": rarest,
            "paid_data": h.paid_data, "pit_dependency": h.pit_dependency,
            # all panel features are no-lookahead by construction; paid/unsourced = unknown
            "lookahead_risk": "unknown_until_sourced" if h.paid_data else "low",
            "definition_stable": bool(deps) and len(h.falsification_conditions) >= 1,
            "max_overlap_jaccard": max_ov, "max_overlap_with": max_ov_id,
        })
    return out
