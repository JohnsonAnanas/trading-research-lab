"""In-memory feature registry (Step 48, stdlib only).

A tiny registry for feature **definitions** and **sets**. In-memory only for
this step — persistence into the SQLite experiment registry (45F
``feature_set`` table) comes later. No DB, no network, no calculation.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from .contracts import FeatureDefinition, FeatureSetDefinition
from .validation import (
    compute_feature_definition_hash,
    validate_feature_definition,
    validate_feature_set,
)


class FeatureRegistryError(ValueError):
    """Raised on a conflicting registration."""


class FeatureRegistry:
    """Holds validated feature definitions and sets, keyed by id."""

    def __init__(self) -> None:
        self._defs: Dict[str, FeatureDefinition] = {}
        self._sets: Dict[str, FeatureSetDefinition] = {}

    # -- definitions -------------------------------------------------------- #
    def register_definition(self, defn: FeatureDefinition) -> str:
        """Validate + register. Re-registering an identical definition is a no-op;
        re-registering the same ``feature_id`` with different content raises."""
        validate_feature_definition(defn)
        existing = self._defs.get(defn.feature_id)
        if existing is not None and compute_feature_definition_hash(
            existing
        ) != compute_feature_definition_hash(defn):
            raise FeatureRegistryError(
                f"conflicting definition already registered for {defn.feature_id!r}"
            )
        self._defs[defn.feature_id] = defn
        return defn.feature_id

    def get_definition(self, feature_id: str) -> Optional[FeatureDefinition]:
        return self._defs.get(feature_id)

    def list_by_family(self, family: str) -> List[FeatureDefinition]:
        return [
            self._defs[k]
            for k in sorted(self._defs)
            if self._defs[k].family == family
        ]

    def list_approved(self) -> List[FeatureDefinition]:
        return [
            self._defs[k] for k in sorted(self._defs) if self._defs[k].status == "approved"
        ]

    def all_definitions(self) -> List[FeatureDefinition]:
        return [self._defs[k] for k in sorted(self._defs)]

    # -- feature sets ------------------------------------------------------- #
    def register_feature_set(self, feature_set: FeatureSetDefinition) -> str:
        validate_feature_set(feature_set, self)
        self._sets[feature_set.feature_set_id] = feature_set
        return feature_set.feature_set_id

    def get_feature_set(self, feature_set_id: str) -> Optional[FeatureSetDefinition]:
        return self._sets.get(feature_set_id)
