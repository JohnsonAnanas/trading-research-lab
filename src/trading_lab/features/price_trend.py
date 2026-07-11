"""First real price-trend features (Step 59) — SPY/QQQ only.

Computes the Step-48 ``price_trend`` features from the fetched Tiingo lake using
the Step-50 calculators (no-lookahead, current bar excluded from the SMA). These
are the **first real features**, NOT production point-in-time truth: the MVP
dataset carries ``known_at = fetch_time`` (non-PIT), so every output is flagged
with that caveat. **No regime classification, no signal, no strategy, no
backtest.** Does not import the regime monitor.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from ..data.contracts import parse_iso_datetime
from ..data.lake import write_jsonl_rows
from .calculators import log_return, price_above_sma, simple_moving_average
from .contracts import FeatureValue
from .definitions import get_feature_definition
from .lake_loader import (
    ensure_quality_audit_allows_features,
    load_manifest_index,
    load_ohlcv_rows_from_manifest,
    max_known_at_date,
    rows_to_time_series,
)
from .time_series import asof_points
from .validation import compute_feature_value_hash, validate_feature_value

KNOWN_AT_POLICY = "fetch_time_as_known_at_mvp_non_pit"
RETURN_LOOKBACK = 63
SMA_WINDOW = 200
DEFAULT_SYMBOLS = ("SPY", "QQQ")


@dataclass
class PriceTrendFeatureResult:
    symbol: str
    asof_date: str
    source_snapshot_id: str
    feature_values: List[FeatureValue] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    is_trade_signal: bool = False


def _caveat_metadata(extra: dict) -> dict:
    md = {
        "known_at_policy": KNOWN_AT_POLICY,
        "point_in_time_caveat": True,
        "source_is_non_pit_mvp": True,
    }
    md.update(extra)
    return md


def _make_value(feature_id, instrument_id, asof_date, ref_point, value, value_type, metadata):
    defn = get_feature_definition(feature_id)
    fv = FeatureValue(
        feature_id=feature_id,
        instrument_id=instrument_id,
        asof_date=asof_date,
        event_time=ref_point.event_time,
        known_at=ref_point.known_at,
        value=value,
        value_type=value_type,
        source_snapshot_id=ref_point.source_snapshot_id,
        feature_version=defn.version,
        metadata=_caveat_metadata(metadata),
    )
    fv.content_hash = compute_feature_value_hash(fv)
    validate_feature_value(fv, defn)
    return fv


def compute_price_trend_features_for_symbol(
    series, symbol: str, asof_date: str
) -> PriceTrendFeatureResult:
    """Compute return_63d + price_above_sma200 for one symbol as of ``asof_date``.

    ``asof_date`` is the decision date: only bars with ``known_at <= asof_date``
    are visible (no lookahead). Raises ``InsufficientHistoryError`` if the window
    cannot be satisfied from visible bars.
    """
    sl = symbol.lower()
    visible = asof_points(series, asof_date)  # raises nothing, may be empty
    if not visible:
        from .calculators import InsufficientHistoryError
        raise InsufficientHistoryError(
            f"{symbol}: no bars known by asof {asof_date} (known_at after asof?)"
        )
    ref = visible[-1]
    instrument_id = series.series_id.rsplit(":", 1)[0]  # strip ':close'

    ret = log_return(series, asof_date, RETURN_LOOKBACK)
    sma = simple_moving_average(series, asof_date, SMA_WINDOW)
    above = price_above_sma(series, asof_date, SMA_WINDOW)
    latest_close = ref.value

    common_meta = {"reference_bar_date": ref.date, "latest_close": round(latest_close, 6)}
    values = [
        _make_value(
            f"{sl}_return_63d", instrument_id, asof_date, ref, round(ret, 8), "float",
            {**common_meta, "lookback_days": RETURN_LOOKBACK, "formula": "ln(close[t]/close[t-63])"},
        ),
        _make_value(
            f"{sl}_price_above_sma200", instrument_id, asof_date, ref, bool(above), "bool",
            {**common_meta, "window_days": SMA_WINDOW, "sma200": round(sma, 6),
             "current_bar_excluded_from_sma": True},
        ),
    ]
    return PriceTrendFeatureResult(
        symbol=symbol, asof_date=asof_date, source_snapshot_id=ref.source_snapshot_id,
        feature_values=values,
        warnings=["known_at = fetch time (MVP, non-PIT): not production point-in-time truth"],
    )


def compute_spy_qqq_price_trend_features(
    manifest_path: str,
    audit_path: str,
    asof_date: Optional[str] = None,
    output_path: Optional[str] = None,
) -> dict:
    """Load SPY/QQQ from the lake, check the audit, compute price-trend features.

    ``asof_date`` defaults to the dataset's known_at (fetch) date — the earliest
    date at which the non-PIT MVP data is "known". Optionally writes a JSONL
    feature artefact (gitignored). Returns an aggregate/latest summary (no full
    series). Never classifies a regime, emits a signal or backtests.
    """
    ensure_quality_audit_allows_features(audit_path)
    rows_map = load_ohlcv_rows_from_manifest(manifest_path, symbols=list(DEFAULT_SYMBOLS))
    index = load_manifest_index(manifest_path)

    series_map = {
        sym: rows_to_time_series(sym, rows, source_snapshot_id=index[sym]["snapshot_id"])
        for sym, rows in rows_map.items()
    }
    if asof_date is None:
        # decision date = latest date the data is known by (non-PIT: the fetch date),
        # common to both series so each is fully visible.
        asof_date = min(max_known_at_date(s) for s in series_map.values())

    results: Dict[str, PriceTrendFeatureResult] = {}
    all_values: List[FeatureValue] = []
    for sym in DEFAULT_SYMBOLS:
        res = compute_price_trend_features_for_symbol(series_map[sym], sym, asof_date)
        results[sym] = res
        all_values.extend(res.feature_values)

    artefact_path = None
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl_rows(str(p), all_values)
        artefact_path = str(p)

    def _latest(sym):
        vals = {v.feature_id: v for v in results[sym].feature_values}
        rid, aid = f"{sym.lower()}_return_63d", f"{sym.lower()}_price_above_sma200"
        return {
            "return_63d": vals[rid].value,
            "price_above_sma200": vals[aid].value,
            "sma200": vals[aid].metadata.get("sma200"),
            "latest_close": vals[aid].metadata.get("latest_close"),
            "reference_bar_date": vals[aid].metadata.get("reference_bar_date"),
            "source_snapshot_id": results[sym].source_snapshot_id,
        }

    return {
        "step": "59",
        "manifest_path": manifest_path,
        "audit_path": audit_path,
        "asof_date": asof_date,
        "symbols": list(DEFAULT_SYMBOLS),
        "feature_ids": [v.feature_id for v in all_values],
        "latest": {sym: _latest(sym) for sym in DEFAULT_SYMBOLS},
        "known_at_policy": KNOWN_AT_POLICY,
        "point_in_time_caveat": True,
        "source_is_non_pit_mvp": True,
        "is_trade_signal": False,
        "uses_regime_classification": False,
        "uses_strategy": False,
        "uses_backtest": False,
        "feature_artifact_path": artefact_path,
        "n_feature_values": len(all_values),
    }
