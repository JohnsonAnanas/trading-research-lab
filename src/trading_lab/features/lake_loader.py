"""Load fetched OHLCV from the lake into point-in-time time series (Step 59).

Read-only bridge from the gitignored lake (written by the Tiingo executor) to the
``TimeSeriesPoint`` structures the calculators consume. **No network, no token,
no new market data.** Refuses to proceed if the data-quality audit FAILed.

``features`` may import ``data`` (allowed). It must never import ``research``,
``execution_quarantine`` or the regime monitor.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

from ..data.contracts import parse_iso_datetime
from ..data.lake import read_jsonl_rows
from .time_series import SyntheticTimeSeries, TimeSeriesPoint, sort_points_by_date


class LakeLoadError(Exception):
    """Raised when the manifest/lake cannot be resolved or the audit forbids use."""


def _load_manifest(manifest_path: str) -> dict:
    with open(manifest_path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_manifest_index(manifest_path: str) -> Dict[str, dict]:
    """Map symbol -> manifest entry (successful instruments only)."""
    manifest = _load_manifest(manifest_path)
    return {
        e["symbol"]: e
        for e in manifest.get("instruments", [])
        if e.get("status") == "ok" and "lake_path" in e
    }


def load_ohlcv_rows_from_manifest(
    manifest_path: str, symbols: Optional[List[str]] = None
) -> Dict[str, List[dict]]:
    """Read OHLCV rows (list of dicts) per symbol from the lake paths in a manifest.

    Refuses symbols absent from the manifest; raises if a lake file is missing.
    """
    index = load_manifest_index(manifest_path)
    wanted = list(symbols) if symbols is not None else list(index)
    out: Dict[str, List[dict]] = {}
    for sym in wanted:
        if sym not in index:
            raise LakeLoadError(f"symbol {sym!r} not in manifest (or not successful)")
        lake_path = index[sym]["lake_path"]
        if not Path(lake_path).exists():
            raise LakeLoadError(f"lake file missing for {sym!r}: {lake_path}")
        out[sym] = read_jsonl_rows(lake_path)
    return out


def rows_to_time_series(
    symbol: str,
    rows: List[dict],
    price_field: str = "close",
    *,
    source_snapshot_id: str = "",
    exchange: str = "US",
) -> SyntheticTimeSeries:
    """Build a PIT time series from OHLCV rows, preserving event_time/known_at/lineage."""
    instrument_id = rows[0].get("instrument_id") if rows else f"tiingo:{exchange}:{symbol.upper()}"
    series_id = f"{instrument_id}:{price_field}"
    points: List[TimeSeriesPoint] = []
    for r in rows:
        points.append(TimeSeriesPoint(
            series_id=series_id,
            date=r["date"],
            value=float(r[price_field]),
            event_time=r.get("event_time", f"{r['date']}T00:00:00+00:00"),
            known_at=r.get("known_at", f"{r['date']}T00:00:00+00:00"),
            source_snapshot_id=source_snapshot_id or r.get("source_snapshot_id", ""),
        ))
    return SyntheticTimeSeries(series_id=series_id, points=sort_points_by_date(points))


def max_known_at_date(series: SyntheticTimeSeries) -> str:
    """Latest ``known_at`` calendar date among the series points (ISO)."""
    if not series.points:
        raise LakeLoadError(f"series {series.series_id} has no points")
    return max(parse_iso_datetime(p.known_at).date() for p in series.points).isoformat()


def ensure_quality_audit_allows_features(audit_path: str) -> dict:
    """Allow features only if the Step-58 audit verdict is PASS or WARN (not FAIL)."""
    with open(audit_path, "r", encoding="utf-8") as fh:
        audit = json.load(fh)
    status = audit.get("overall_status")
    if status == "FAIL":
        raise LakeLoadError("data-quality audit verdict is FAIL — refusing to compute features")
    if status not in ("PASS", "WARN"):
        raise LakeLoadError(f"unrecognized audit verdict: {status!r}")
    return audit
