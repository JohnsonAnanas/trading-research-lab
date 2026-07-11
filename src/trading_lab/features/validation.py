"""Feature store validation + deterministic hashing (Step 48, stdlib only).

Enforces the contracts in :mod:`trading_lab.features.contracts`, in particular
the temporal/anti-lookahead rules (``known_at >= event_time``,
``asof_date <= known_at`` date, mandatory ``known_at`` for approved features,
mandatory ``source_snapshot_id`` lineage). No calculation on real data.
"""
from __future__ import annotations

import re
from datetime import date

from ..data.contracts import is_iso_date, parse_iso_datetime
from ..data.registry.models import content_hash_text, stable_json_dumps
from .contracts import (
    FEATURE_FAMILIES,
    FEATURE_STATUSES,
    FeatureDefinition,
    FeatureSetDefinition,
    FeatureValue,
)

_SNAKE_RE = re.compile(r"^[a-z][a-z0-9_]*$")


class FeatureValidationError(ValueError):
    """Raised when a feature definition / value / set violates the contract."""


# --------------------------------------------------------------------------- #
# Deterministic hashing
# --------------------------------------------------------------------------- #
def compute_feature_definition_hash(defn: FeatureDefinition) -> str:
    """SHA-256 over the full definition content (stable key order)."""
    payload = {
        "feature_id": defn.feature_id,
        "name": defn.name,
        "family": defn.family,
        "description": defn.description,
        "input_datasets": list(defn.input_datasets),
        "output_type": defn.output_type,
        "frequency": defn.frequency,
        "lookback_days": defn.lookback_days,
        "requires_known_at": defn.requires_known_at,
        "point_in_time_safe": defn.point_in_time_safe,
        "revision_sensitive": defn.revision_sensitive,
        "allowed_lag_days": defn.allowed_lag_days,
        "owner": defn.owner,
        "version": defn.version,
        "status": defn.status,
        "formula_description": defn.formula_description,
        "failure_modes": list(defn.failure_modes),
        "metadata": defn.metadata,
    }
    return content_hash_text(stable_json_dumps(payload))


def compute_feature_value_hash(value: FeatureValue) -> str:
    """SHA-256 over the value content (excludes the ``content_hash`` field itself)."""
    payload = {
        "feature_id": value.feature_id,
        "instrument_id": value.instrument_id,
        "asof_date": value.asof_date,
        "event_time": value.event_time,
        "known_at": value.known_at,
        "value": value.value,
        "value_type": value.value_type,
        "source_snapshot_id": value.source_snapshot_id,
        "feature_version": value.feature_version,
        "metadata": value.metadata,
    }
    return content_hash_text(stable_json_dumps(payload))


def compute_feature_set_hash(feature_set: FeatureSetDefinition) -> str:
    """SHA-256 over the set identity (name/version/sorted feature_ids)."""
    payload = {
        "name": feature_set.name,
        "version": feature_set.version,
        "feature_ids": sorted(feature_set.feature_ids),
        "purpose": feature_set.purpose,
    }
    return content_hash_text(stable_json_dumps(payload))


# --------------------------------------------------------------------------- #
# Definition validation
# --------------------------------------------------------------------------- #
def validate_feature_definition(defn: FeatureDefinition) -> FeatureDefinition:
    """Raise :class:`FeatureValidationError` on any contract violation; else return."""
    if not defn.feature_id or not _SNAKE_RE.match(defn.feature_id):
        raise FeatureValidationError(
            f"feature_id must be non-empty snake_case: {defn.feature_id!r}"
        )
    if not defn.name:
        raise FeatureValidationError(f"{defn.feature_id}: empty name")
    if defn.family not in FEATURE_FAMILIES:
        raise FeatureValidationError(
            f"{defn.feature_id}: family {defn.family!r} not in approved family set"
        )
    if defn.status not in FEATURE_STATUSES:
        raise FeatureValidationError(
            f"{defn.feature_id}: status {defn.status!r} not in {sorted(FEATURE_STATUSES)}"
        )
    if not defn.version:
        raise FeatureValidationError(f"{defn.feature_id}: empty version")
    if not defn.input_datasets:
        raise FeatureValidationError(f"{defn.feature_id}: input_datasets must be non-empty")
    if not defn.output_type:
        raise FeatureValidationError(f"{defn.feature_id}: empty output_type")
    if not defn.failure_modes:
        raise FeatureValidationError(f"{defn.feature_id}: failure_modes must be non-empty")
    if defn.lookback_days < 0:
        raise FeatureValidationError(f"{defn.feature_id}: lookback_days must be >= 0")

    if defn.status == "approved":
        if not defn.requires_known_at:
            raise FeatureValidationError(
                f"{defn.feature_id}: approved features must require known_at"
            )
        if not defn.point_in_time_safe:
            raise FeatureValidationError(
                f"{defn.feature_id}: point_in_time_safe=False cannot be approved"
            )
    if defn.revision_sensitive and defn.allowed_lag_days is None:
        if not defn.metadata.get("vintage_note"):
            raise FeatureValidationError(
                f"{defn.feature_id}: revision_sensitive=True requires allowed_lag_days "
                f"or a metadata 'vintage_note'"
            )
    return defn


# --------------------------------------------------------------------------- #
# Value validation
# --------------------------------------------------------------------------- #
def validate_known_at(value: FeatureValue) -> None:
    """known_at and event_time must be ISO datetimes with known_at >= event_time."""
    try:
        ev = parse_iso_datetime(value.event_time)
        kn = parse_iso_datetime(value.known_at)
    except (ValueError, TypeError):
        raise FeatureValidationError(
            f"{value.feature_id}: event_time/known_at must be ISO datetimes "
            f"({value.event_time!r}, {value.known_at!r})"
        )
    if kn < ev:
        raise FeatureValidationError(
            f"{value.feature_id}: known_at ({value.known_at}) < event_time "
            f"({value.event_time})"
        )


def validate_feature_value(
    value: FeatureValue, definition: FeatureDefinition = None
) -> FeatureValue:
    """Raise :class:`FeatureValidationError` on any violation; else return the value."""
    if not value.feature_id:
        raise FeatureValidationError("feature value has empty feature_id")
    if not value.source_snapshot_id:
        raise FeatureValidationError(
            f"{value.feature_id}: feature value must reference a source_snapshot_id"
        )
    if not value.value_type:
        raise FeatureValidationError(f"{value.feature_id}: empty value_type")
    if value.value is None:
        raise FeatureValidationError(f"{value.feature_id}: value is None")
    if not is_iso_date(value.asof_date):
        raise FeatureValidationError(
            f"{value.feature_id}: asof_date not ISO YYYY-MM-DD: {value.asof_date!r}"
        )

    validate_known_at(value)

    asof_d = date.fromisoformat(value.asof_date)
    known_d = parse_iso_datetime(value.known_at).date()
    if asof_d > known_d and not value.metadata.get("asof_after_known_at_ok"):
        raise FeatureValidationError(
            f"{value.feature_id}: asof_date ({value.asof_date}) is after known_at "
            f"date ({known_d.isoformat()}); document via metadata "
            f"'asof_after_known_at_ok' if intentional"
        )

    if definition is not None:
        if value.feature_id != definition.feature_id:
            raise FeatureValidationError(
                f"value.feature_id {value.feature_id!r} != definition.feature_id "
                f"{definition.feature_id!r}"
            )
        if definition.requires_known_at and not value.known_at:
            raise FeatureValidationError(
                f"{value.feature_id}: definition requires known_at but it is empty"
            )
    return value


# --------------------------------------------------------------------------- #
# Feature-set validation
# --------------------------------------------------------------------------- #
def validate_feature_set(feature_set: FeatureSetDefinition, registry) -> FeatureSetDefinition:
    """The set must be non-empty and reference only ids known to ``registry``."""
    if not feature_set.feature_ids:
        raise FeatureValidationError(
            f"{feature_set.feature_set_id}: feature_ids must be non-empty"
        )
    unknown = [
        fid for fid in feature_set.feature_ids if registry.get_definition(fid) is None
    ]
    if unknown:
        raise FeatureValidationError(
            f"{feature_set.feature_set_id}: references unknown feature_ids: {unknown}"
        )
    return feature_set
