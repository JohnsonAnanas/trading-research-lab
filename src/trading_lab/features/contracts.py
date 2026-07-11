"""Feature store contracts (Step 48, stdlib only).

Three record shapes — **definition** (what a feature *is*), **value** (one
point-in-time observation of it), **set** (a versioned bundle of definitions).
Pure declarations + dataclasses; **no calculation on real data**, no network.

The temporal invariant of the whole lab applies (cf
``studies/07_architecture_decisions/time_semantics_and_lookahead.md``): every
feature value carries ``event_time`` and ``known_at``, and a decision at ``t``
may only see values with ``known_at <= t``.

``features`` may depend on ``data`` (generic deterministic helpers reused from
the data layer); it must never import ``research``/``execution_quarantine``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, Sequence

from ..data.contracts import iso_now

# --------------------------------------------------------------------------- #
# Controlled vocabularies
# --------------------------------------------------------------------------- #
#: Lifecycle of a feature definition.
FEATURE_STATUSES = frozenset({"proposed", "approved", "deprecated", "rejected"})

#: Families a feature may belong to (regime-monitor oriented, cf Step 47).
FEATURE_FAMILIES = frozenset({
    "price_trend",
    "volatility",
    "credit",
    "rates",
    "liquidity",
    "inflation",
    "breadth",
    "leadership",
    "positioning",
    "macro_growth",
    "risk_appetite",
    "data_quality",
})


# --------------------------------------------------------------------------- #
# Records
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class FeatureDefinition:
    """What a feature *is* — its contract, PIT status and failure modes.

    A definition computes nothing. ``point_in_time_safe`` asserts the feature
    *can* be produced without lookahead given an appropriate source;
    ``revision_sensitive`` flags series whose values get revised (then a
    vintage source / ``allowed_lag_days`` is required).
    """
    feature_id: str
    name: str
    family: str
    description: str
    input_datasets: Sequence[str]
    output_type: str
    frequency: str
    lookback_days: int
    requires_known_at: bool
    point_in_time_safe: bool
    revision_sensitive: bool
    allowed_lag_days: Optional[int]
    owner: str
    version: str
    status: str
    formula_description: str
    failure_modes: Sequence[str]
    metadata: dict = field(default_factory=dict)


@dataclass
class FeatureValue:
    """One point-in-time observation of a feature for an instrument/asof date.

    ``asof_date`` is the reference date the value describes; ``event_time`` is
    when the underlying fact occurred; ``known_at`` is when it became knowable
    (the time that matters for decisions). Always references the
    ``source_snapshot_id`` it was derived from (lineage).
    """
    feature_id: str
    instrument_id: str
    asof_date: str
    event_time: str
    known_at: str
    value: Any
    value_type: str
    source_snapshot_id: str
    feature_version: str
    content_hash: str = ""
    metadata: dict = field(default_factory=dict)


@dataclass
class FeatureSetDefinition:
    """A versioned bundle of feature definitions (referenced by id)."""
    feature_set_id: str
    name: str
    version: str
    feature_ids: Sequence[str]
    created_at: str = field(default_factory=iso_now)
    definition_hash: str = ""
    purpose: str = ""
    metadata: dict = field(default_factory=dict)
