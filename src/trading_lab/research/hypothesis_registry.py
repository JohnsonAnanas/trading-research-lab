"""Register edge hypotheses into the RegistryStore (Step 103).

Maps each :class:`EdgeHypothesis` to a registry ``hypothesis`` row (grouped under
one ``thesis`` per category) with required datasets, feature dependencies, and a
coverage-derived ``status`` (``RESEARCH_READY`` if every feature dependency is
available and no paid data is required, else ``IDEA``). Idempotent (upserts).
**No strategy, no backtest, no signal.**
"""
from __future__ import annotations

from typing import Iterable, List, Optional

from ..data.registry.models import HypothesisRecord, ThesisRecord
from ..data.registry.store import RegistryStore
from .hypothesis_ontology import CATEGORIES, EdgeHypothesis

IDEA, RESEARCH_READY = "IDEA", "RESEARCH_READY"


def coverage_status(hyp: EdgeHypothesis, available_features: Iterable[str]) -> tuple:
    """Return (status, missing_features). RESEARCH_READY iff every feature dependency is available.

    Coverage is purely about whether the inputs exist (a paid feature counts as missing
    until it is in ``available_features``). The ``paid_data`` flag itself drives the
    NEEDS_DATA tier in prioritization, not the registry status.
    """
    avail = set(available_features)
    missing = [f for f in hyp.feature_dependencies if f not in avail]
    return (RESEARCH_READY if not missing else IDEA), missing


def _thesis_id(category: str) -> str:
    return f"th_edge_{category}"


#: Lifecycle statuses for the hypothesis queue (Step 138).
ACTIVE_OOS_WATCH = "ACTIVE_OOS_WATCH"
RESEARCH_READY_WAITING = "RESEARCH_READY_WAITING"
KILL = "KILL"


def apply_status_map(store: RegistryStore, status_map: dict) -> dict:
    """Idempotently set the status of already-registered hypotheses (queue discipline).

    ``status_map`` keys are bare hyp ids (e.g. ``"H09"``). Re-applying the same map is a
    no-op on counts (upsert). Raises if a hypothesis is not registered.
    """
    applied = {}
    for hyp_id, status in status_map.items():
        rec = store.get_hypothesis(f"hyp_{hyp_id}")
        if rec is None:
            raise KeyError(f"hypothesis not registered: {hyp_id}")
        rec.status = status
        store.upsert_hypothesis(rec)
        applied[hyp_id] = status
    return applied


def register_hypotheses(
    store: RegistryStore, hyps: List[EdgeHypothesis], available_features: Iterable[str],
) -> dict:
    """Upsert one thesis per category + all hypotheses. Returns a summary dict."""
    store.initialize_schema()
    avail = set(available_features)

    # one thesis per category (deterministic id -> idempotent)
    for cat in CATEGORIES:
        store.upsert_thesis(ThesisRecord(
            thesis_id=_thesis_id(cat), title=f"Edge thesis: {cat}",
            description=f"Falsifiable edge hypotheses in the {cat} family (read-only research).",
            prior_reasoning="Derived from regime map v4 + breadth + credit proxy (Step 100).",
            falsification_criteria="See per-hypothesis falsification_conditions; killed before any backtest.",
            status="RESEARCH", metadata={"category": cat},
        ))

    statuses = {}
    for h in hyps:
        status, missing = coverage_status(h, avail)
        statuses[h.hyp_id] = status
        store.upsert_hypothesis(HypothesisRecord(
            hypothesis_id=f"hyp_{h.hyp_id}", thesis_id=_thesis_id(h.category),
            title=f"{h.hyp_id}: {h.thesis}", statement=h.statement,
            expected_edge=f"{h.mechanism} || why-not-beta: {h.why_not_beta}",
            test_design="FALSIFY IF: " + "; ".join(h.falsification_conditions),
            status=status,
            metadata={
                "category": h.category, "required_datasets": h.required_datasets,
                "feature_dependencies": h.feature_dependencies, "missing_features": missing,
                "false_positive_risk": h.false_positive_risk, "expected_horizon": h.expected_horizon,
                "paid_data": h.paid_data, "pit_dependency": h.pit_dependency,
                "screen_regimes": h.screen_regimes,
                "is_trade_signal": False, "uses_strategy": False, "uses_backtest": False,
            },
        ))
    return {
        "n_theses": len(CATEGORIES), "n_hypotheses": len(hyps),
        "n_research_ready": sum(1 for s in statuses.values() if s == RESEARCH_READY),
        "n_idea": sum(1 for s in statuses.values() if s == IDEA),
        "statuses": statuses,
    }
