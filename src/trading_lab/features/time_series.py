"""Synthetic time series for feature calculators (Step 50, stdlib only).

A tiny point-in-time time-series container used **only** to exercise the feature
calculators on **synthetic** data. Every point carries ``event_time`` and
``known_at`` so the no-lookahead rules apply. **No real market data, no network,
no pandas.**
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import List, Sequence

from ..data.contracts import is_iso_date, parse_iso_datetime

DEFAULT_EVENT_HOUR = "T21:00:00+00:00"
DEFAULT_KNOWN_HOUR = "T23:00:00+00:00"


class TimeSeriesError(Exception):
    """Raised on malformed series or a lookahead guard failure."""


@dataclass(frozen=True)
class TimeSeriesPoint:
    series_id: str
    date: str
    value: float
    event_time: str
    known_at: str
    source_snapshot_id: str


@dataclass
class SyntheticTimeSeries:
    series_id: str
    points: List[TimeSeriesPoint] = field(default_factory=list)


def make_synthetic_series(
    series_id: str,
    start_date: str,
    values: Sequence[float],
    *,
    source_snapshot_id: str = "snap_synthetic_test",
    event_hour: str = DEFAULT_EVENT_HOUR,
    known_hour: str = DEFAULT_KNOWN_HOUR,
    known_at_lag_days: int = 0,
) -> SyntheticTimeSeries:
    """Build a daily-consecutive synthetic series from ``start_date``.

    ``known_at`` = the point's date (+ ``known_at_lag_days``) at ``known_hour``;
    by default same calendar day, so the bar is visible at its own asof date.
    """
    if not is_iso_date(start_date):
        raise TimeSeriesError(f"start_date not ISO YYYY-MM-DD: {start_date!r}")
    d0 = date.fromisoformat(start_date)
    points: List[TimeSeriesPoint] = []
    for i, v in enumerate(values):
        d = d0 + timedelta(days=i)
        kd = d + timedelta(days=known_at_lag_days)
        points.append(
            TimeSeriesPoint(
                series_id=series_id,
                date=d.isoformat(),
                value=float(v),
                event_time=f"{d.isoformat()}{event_hour}",
                known_at=f"{kd.isoformat()}{known_hour}",
                source_snapshot_id=source_snapshot_id,
            )
        )
    return SyntheticTimeSeries(series_id=series_id, points=points)


def sort_points_by_date(points: Sequence[TimeSeriesPoint]) -> List[TimeSeriesPoint]:
    """Ascending by ``date`` (then ``known_at`` for stability)."""
    return sorted(points, key=lambda p: (p.date, p.known_at))


def asof_points(
    series: SyntheticTimeSeries, asof_date: str
) -> List[TimeSeriesPoint]:
    """Points **visible** at ``asof_date`` — i.e. ``known_at`` on/before it —
    sorted ascending. This is the anti-lookahead filter every calculator uses."""
    if not is_iso_date(asof_date):
        raise TimeSeriesError(f"asof_date not ISO YYYY-MM-DD: {asof_date!r}")
    asof = date.fromisoformat(asof_date)
    visible = [
        p for p in series.points if parse_iso_datetime(p.known_at).date() <= asof
    ]
    return sort_points_by_date(visible)


def assert_known_at_available(
    points: Sequence[TimeSeriesPoint], asof_date: str
) -> None:
    """Guard: raise if any point would be a lookahead (``known_at`` > asof) or the
    set is empty."""
    if not points:
        raise TimeSeriesError(f"no points available at asof {asof_date}")
    asof = date.fromisoformat(asof_date)
    for p in points:
        if parse_iso_datetime(p.known_at).date() > asof:
            raise TimeSeriesError(
                f"lookahead: {p.series_id} {p.date} known_at {p.known_at} > asof {asof_date}"
            )
