"""Cross-asset price / risk-appetite features (Step 61).

Computes 63-day log returns for the fetched ETFs and the catalogue relatives
(leadership / breadth / risk-appetite / commodity) from the Tiingo lake, reusing
the Step-50 calculators. **These are preparatory numeric features only — NO
regime classification, NO signal, NO strategy, NO backtest, NO fetch, NO token.**
Does not import the regime monitor.

ETF-specific raw returns that are not in the Step-48 catalogue (rsp/hyg/tlt/shy/
dbc_return_63d) are emitted as **supporting** features (metadata
``supporting=true``, ``in_catalogue=false``); catalogue ids are validated against
their Step-48 definitions.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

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

#: All ETFs whose closes are needed for the Step-61 features.
REQUIRED_SYMBOLS = ("SPY", "QQQ", "RSP", "HYG", "TLT", "SHY", "DBC")

#: Catalogue relatives: (feature_id, left, right, family).
_RELATIVES = (
    ("qqq_spy_relative_63d", "QQQ", "SPY", "leadership"),
    ("rsp_spy_relative_63d", "RSP", "SPY", "breadth"),
    ("hyg_tlt_relative_63d", "HYG", "TLT", "risk_appetite"),
    ("shy_spy_relative_63d", "SHY", "SPY", "risk_appetite"),
)


class CrossAssetError(Exception):
    """Raised when a required symbol/return is missing."""


@dataclass
class CrossAssetFeatureResult:
    asof_date: str
    symbols: List[str]
    feature_values: List[FeatureValue] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    is_trade_signal: bool = False
    uses_regime_classification: bool = False


def _caveats(extra: dict) -> dict:
    md = {
        "known_at_policy": KNOWN_AT_POLICY,
        "point_in_time_caveat": True,
        "source_is_non_pit_mvp": True,
        "is_trade_signal": False,
        "uses_regime_classification": False,
    }
    md.update(extra)
    return md


def _make_value(
    feature_id, instrument_id, asof_date, ref_point, value, value_type, family,
    *, supporting, source_symbols, source_snapshot_ids, extra=None,
):
    version = "0.1.0"
    in_catalogue = False
    defn = None
    try:
        defn = get_feature_definition(feature_id)
        version = defn.version
        in_catalogue = True
    except KeyError:
        defn = None
    md = _caveats({
        "family": family,
        "supporting": supporting,
        "in_catalogue": in_catalogue,
        "source_symbols": list(source_symbols),
        "source_snapshot_ids": list(source_snapshot_ids),
        "reference_bar_date": ref_point.date,
    })
    md.update(extra or {})
    fv = FeatureValue(
        feature_id=feature_id, instrument_id=instrument_id, asof_date=asof_date,
        event_time=ref_point.event_time, known_at=ref_point.known_at, value=value,
        value_type=value_type, source_snapshot_id="+".join(source_snapshot_ids),
        feature_version=version, metadata=md,
    )
    fv.content_hash = compute_feature_value_hash(fv)
    validate_feature_value(fv, defn)
    return fv


def compute_symbol_return_features(
    series_by_symbol: Dict, asof_date: str, lookback_days: int = RETURN_LOOKBACK
) -> Dict[str, dict]:
    """Return {symbol: {"return": float, "ref_point": TimeSeriesPoint}} (63d log return)."""
    out: Dict[str, dict] = {}
    for sym, series in series_by_symbol.items():
        visible = asof_points(series, asof_date)
        if not visible:
            from .calculators import InsufficientHistoryError
            raise InsufficientHistoryError(f"{sym}: no bars known by asof {asof_date}")
        out[sym] = {
            "return": log_return(series, asof_date, lookback_days),
            "ref_point": visible[-1],
        }
    return out


def compute_relative_feature(
    feature_id, left_symbol, right_symbol, returns: Dict[str, dict], family, asof_date
) -> FeatureValue:
    """left_return - right_return as a catalogue relative FeatureValue."""
    for sym in (left_symbol, right_symbol):
        if sym not in returns:
            raise CrossAssetError(f"relative {feature_id}: missing return for {sym}")
    left, right = returns[left_symbol], returns[right_symbol]
    value = left["return"] - right["return"]
    lp, rp = left["ref_point"], right["ref_point"]
    left_iid = lp.series_id.rsplit(":", 1)[0]
    right_iid = rp.series_id.rsplit(":", 1)[0]
    return _make_value(
        feature_id, f"{left_iid}|{right_iid}", asof_date, lp, round(value, 8), "float", family,
        supporting=False, source_symbols=[left_symbol, right_symbol],
        source_snapshot_ids=[lp.source_snapshot_id, rp.source_snapshot_id],
        extra={"formula": f"{left_symbol.lower()}_return_63d - {right_symbol.lower()}_return_63d"},
    )


def compute_cross_asset_features(
    manifest_path: str,
    audit_path: str,
    asof_date: Optional[str] = None,
    output_path: Optional[str] = None,
) -> dict:
    """Load the ETFs, check the audit, compute cross-asset features. Read-only."""
    ensure_quality_audit_allows_features(audit_path)
    rows_map = load_ohlcv_rows_from_manifest(manifest_path, symbols=list(REQUIRED_SYMBOLS))
    index = load_manifest_index(manifest_path)
    series_by_symbol = {
        sym: rows_to_time_series(sym, rows, source_snapshot_id=index[sym]["snapshot_id"])
        for sym, rows in rows_map.items()
    }
    if asof_date is None:
        asof_date = min(max_known_at_date(s) for s in series_by_symbol.values())

    returns = compute_symbol_return_features(series_by_symbol, asof_date)
    values: List[FeatureValue] = []

    # --- per-symbol 63d returns (catalogue spy/qqq; others supporting) ----- #
    catalogue_returns = {"SPY": "spy_return_63d", "QQQ": "qqq_return_63d"}
    for sym in REQUIRED_SYMBOLS:
        rp = returns[sym]["ref_point"]
        iid = rp.series_id.rsplit(":", 1)[0]
        fid = catalogue_returns.get(sym, f"{sym.lower()}_return_63d")
        supporting = sym not in catalogue_returns
        values.append(_make_value(
            fid, iid, asof_date, rp, round(returns[sym]["return"], 8), "float", "price_trend",
            supporting=supporting, source_symbols=[sym], source_snapshot_ids=[rp.source_snapshot_id],
            extra={"lookback_days": RETURN_LOOKBACK, "formula": "ln(close[t]/close[t-63])"},
        ))

    # --- catalogue relatives ----------------------------------------------- #
    for fid, left, right, family in _RELATIVES:
        values.append(compute_relative_feature(fid, left, right, returns, family, asof_date))

    # --- commodity_return_63d (= dbc) -------------------------------------- #
    dbc = returns["DBC"]
    dbc_iid = dbc["ref_point"].series_id.rsplit(":", 1)[0]
    values.append(_make_value(
        "commodity_return_63d", dbc_iid, asof_date, dbc["ref_point"], round(dbc["return"], 8),
        "float", "inflation", supporting=False, source_symbols=["DBC"],
        source_snapshot_ids=[dbc["ref_point"].source_snapshot_id],
        extra={"lookback_days": RETURN_LOOKBACK, "formula": "ln(DBC[t]/DBC[t-63])"},
    ))

    # --- spy/qqq price_above_sma200 (catalogue) ---------------------------- #
    for sym in ("SPY", "QQQ"):
        series = series_by_symbol[sym]
        rp = returns[sym]["ref_point"]
        iid = rp.series_id.rsplit(":", 1)[0]
        sma = simple_moving_average(series, asof_date, SMA_WINDOW)
        above = price_above_sma(series, asof_date, SMA_WINDOW)
        values.append(_make_value(
            f"{sym.lower()}_price_above_sma200", iid, asof_date, rp, bool(above), "bool",
            "price_trend", supporting=False, source_symbols=[sym],
            source_snapshot_ids=[rp.source_snapshot_id],
            extra={"window_days": SMA_WINDOW, "sma200": round(sma, 6),
                   "latest_close": round(rp.value, 6), "current_bar_excluded_from_sma": True},
        ))

    artefact_path = None
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl_rows(str(p), values)
        artefact_path = str(p)

    reference_bar_date = returns["SPY"]["ref_point"].date
    latest = {
        v.feature_id: {
            "value": v.value, "value_type": v.value_type,
            "family": v.metadata["family"], "supporting": v.metadata["supporting"],
            "source_symbols": v.metadata["source_symbols"],
            "source_snapshot_id": v.source_snapshot_id,
        }
        for v in values
    }
    return {
        "step": "61",
        "manifest_path": manifest_path,
        "audit_path": audit_path,
        "asof_date": asof_date,
        "reference_bar_date": reference_bar_date,
        "symbols": list(REQUIRED_SYMBOLS),
        "feature_ids": [v.feature_id for v in values],
        "n_feature_values": len(values),
        "latest": latest,
        "known_at_policy": KNOWN_AT_POLICY,
        "point_in_time_caveat": True,
        "source_is_non_pit_mvp": True,
        "is_trade_signal": False,
        "uses_regime_classification": False,
        "uses_strategy": False,
        "uses_backtest": False,
        "feature_artifact_path": artefact_path,
    }
