"""Synthetic FeatureValue helpers for tests (Step 48, stdlib only).

Produces **fake** feature values with valid temporal fields so the contracts and
validators can be exercised. **No market realism, no real data, no network.**
The synthetic snapshot id is clearly fake so values can never be mistaken for
real ingested data.
"""
from __future__ import annotations

from typing import Iterable, List, Optional

from .contracts import FeatureDefinition, FeatureValue
from .validation import compute_feature_value_hash

SYNTHETIC_SNAPSHOT_ID = "snap_synthetic_test"


def _synthetic_value_for_type(output_type: str, seed: int):
    """A deterministic, plausible (non-realistic) value for an output type."""
    if output_type == "bool":
        return seed % 2 == 0
    if output_type == "int":
        return seed % 5
    # default: float
    return round(0.1 * seed - 0.5, 4)


def make_feature_value(
    feature_id: str = "synthetic_feature",
    *,
    instrument_id: str = "synthetic:NONE",
    asof_date: str = "2026-01-15",
    value=1.23,
    value_type: str = "float",
    source_snapshot_id: str = SYNTHETIC_SNAPSHOT_ID,
    feature_version: str = "0.1.0",
    event_hour: str = "T21:00:00+00:00",
    known_hour: str = "T23:00:00+00:00",
    metadata: Optional[dict] = None,
) -> FeatureValue:
    """Build a single valid synthetic FeatureValue (known_at >= event_time, same day)."""
    fv = FeatureValue(
        feature_id=feature_id,
        instrument_id=instrument_id,
        asof_date=asof_date,
        event_time=f"{asof_date}{event_hour}",
        known_at=f"{asof_date}{known_hour}",
        value=value,
        value_type=value_type,
        source_snapshot_id=source_snapshot_id,
        feature_version=feature_version,
        metadata=dict(metadata or {}),
    )
    fv.content_hash = compute_feature_value_hash(fv)
    return fv


def make_value_for_definition(
    defn: FeatureDefinition, *, asof_date: str = "2026-01-15", seed: int = 1
) -> FeatureValue:
    """Build a synthetic value matching a definition's id/version/output_type."""
    return make_feature_value(
        feature_id=defn.feature_id,
        asof_date=asof_date,
        value=_synthetic_value_for_type(defn.output_type, seed),
        value_type=defn.output_type,
        feature_version=defn.version,
    )


def make_values_for_definitions(
    defns: Iterable[FeatureDefinition], *, asof_date: str = "2026-01-15"
) -> List[FeatureValue]:
    """One synthetic value per definition (deterministic, anti-lookahead-clean)."""
    return [
        make_value_for_definition(defn, asof_date=asof_date, seed=i + 1)
        for i, defn in enumerate(defns)
    ]
