"""No-lookahead validation harness (Step 51, stdlib only).

Detects the classic temporal leaks on feature values and time series:
``known_at`` after asof, ``event_time`` after asof, ``known_at`` before
``event_time``, missing ``source_snapshot_id`` lineage, and current-bar leakage
in a calculator's declared policy. **No data, no network.**
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import List, Sequence

from ..data.contracts import parse_iso_datetime


class LookaheadError(Exception):
    """Raised by :func:`assert_no_lookahead` when violations are found."""


@dataclass
class LookaheadViolation:
    object_id: str
    violation_type: str
    asof_date: str
    known_at: str
    details: str


@dataclass
class LookaheadValidationResult:
    passed: bool
    violations: List[LookaheadViolation] = field(default_factory=list)
    checked_count: int = 0


def _asof(asof_date: str) -> date:
    return date.fromisoformat(asof_date)


def _safe_dt(value: str):
    try:
        return parse_iso_datetime(value)
    except (ValueError, TypeError):
        return None


def validate_feature_values_no_lookahead(
    values: Sequence, asof_date: str
) -> LookaheadValidationResult:
    """Check a batch of FeatureValue for temporal leaks visible at ``asof_date``."""
    asof = _asof(asof_date)
    violations: List[LookaheadViolation] = []
    for v in values:
        oid = f"{getattr(v, 'feature_id', '?')}@{getattr(v, 'asof_date', '?')}"
        kn = _safe_dt(getattr(v, "known_at", ""))
        ev = _safe_dt(getattr(v, "event_time", ""))
        if kn is None or ev is None:
            violations.append(LookaheadViolation(
                oid, "unparseable_time", asof_date, getattr(v, "known_at", ""),
                "event_time/known_at not parseable",
            ))
            continue
        if kn.date() > asof:
            violations.append(LookaheadViolation(
                oid, "known_at_after_asof", asof_date, v.known_at,
                f"known_at {v.known_at} is after asof {asof_date}",
            ))
        if ev.date() > asof:
            violations.append(LookaheadViolation(
                oid, "event_time_after_asof", asof_date, v.known_at,
                f"event_time {v.event_time} is after asof {asof_date}",
            ))
        if kn < ev:
            violations.append(LookaheadViolation(
                oid, "known_at_before_event_time", asof_date, v.known_at,
                f"known_at {v.known_at} < event_time {v.event_time}",
            ))
        if not getattr(v, "source_snapshot_id", ""):
            violations.append(LookaheadViolation(
                oid, "missing_source_snapshot_id", asof_date, v.known_at,
                "feature value has no source_snapshot_id (no lineage)",
            ))
    return LookaheadValidationResult(
        passed=not violations, violations=violations, checked_count=len(values)
    )


def validate_series_no_lookahead(series, asof_date: str) -> LookaheadValidationResult:
    """Check a SyntheticTimeSeries' points for temporal leaks at ``asof_date``."""
    asof = _asof(asof_date)
    violations: List[LookaheadViolation] = []
    points = getattr(series, "points", [])
    for p in points:
        oid = f"{p.series_id}@{p.date}"
        kn = _safe_dt(p.known_at)
        ev = _safe_dt(p.event_time)
        if kn is None or ev is None:
            violations.append(LookaheadViolation(
                oid, "unparseable_time", asof_date, getattr(p, "known_at", ""),
                "event_time/known_at not parseable",
            ))
            continue
        if kn.date() > asof:
            violations.append(LookaheadViolation(
                oid, "known_at_after_asof", asof_date, p.known_at,
                f"known_at {p.known_at} is after asof {asof_date}",
            ))
        if ev.date() > asof:
            violations.append(LookaheadViolation(
                oid, "event_time_after_asof", asof_date, p.known_at,
                f"event_time {p.event_time} is after asof {asof_date}",
            ))
        if kn < ev:
            violations.append(LookaheadViolation(
                oid, "known_at_before_event_time", asof_date, p.known_at,
                f"known_at {p.known_at} < event_time {p.event_time}",
            ))
        if not getattr(p, "source_snapshot_id", ""):
            violations.append(LookaheadViolation(
                oid, "missing_source_snapshot_id", asof_date, p.known_at,
                "series point has no source_snapshot_id (no lineage)",
            ))
    return LookaheadValidationResult(
        passed=not violations, violations=violations, checked_count=len(points)
    )


def detect_current_bar_leakage(calculator_metadata: dict) -> LookaheadValidationResult:
    """Flag a calculator that *should* exclude the current bar but does not.

    ``calculator_metadata`` is a dict like the one from
    :func:`trading_lab.features.calculators.describe_calculator`.
    """
    name = calculator_metadata.get("calculator", "?")
    should = calculator_metadata.get("should_exclude_current_bar", False)
    excludes = calculator_metadata.get("excludes_current_bar", True)
    violations: List[LookaheadViolation] = []
    if should and not excludes:
        violations.append(LookaheadViolation(
            name, "current_bar_leakage", "", "",
            f"calculator {name} should exclude the current bar but includes it",
        ))
    return LookaheadValidationResult(
        passed=not violations, violations=violations, checked_count=1
    )


def assert_no_lookahead(values: Sequence, asof_date: str) -> LookaheadValidationResult:
    """Validate feature values and raise :class:`LookaheadError` on any violation."""
    result = validate_feature_values_no_lookahead(values, asof_date)
    if not result.passed:
        kinds = ", ".join(sorted({v.violation_type for v in result.violations}))
        raise LookaheadError(
            f"{len(result.violations)} lookahead violation(s) at {asof_date}: {kinds}"
        )
    return result
