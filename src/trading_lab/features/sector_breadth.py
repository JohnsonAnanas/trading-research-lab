"""Sector breadth features (Step 89).

Computes sector-rotation / breadth features from the 11 SPDR sector ETFs (fetched
Step 88) plus SPY and DBC. **Read-only numbers only — NO regime classification,
NO signal, NO strategy, NO backtest, NO fetch, NO token.** Does not import the
regime monitor.

The pure core (``breadth_features_from_returns``) is reused by the historical
panel (Step 91) so the daily timeline and the latest snapshot share one
definition. Only ``sector_dispersion_63d`` is a Step-48 catalogue feature; the
others are emitted as **supporting** features (``in_catalogue=false``).
"""
from __future__ import annotations

import math
from pathlib import Path
from statistics import pstdev
from typing import Dict, List, Optional

from ..data.known_at_policy import known_at_for
from ..data.lake import read_jsonl_rows, write_jsonl_rows
from .contracts import FeatureValue
from .definitions import get_feature_definition
from .validation import compute_feature_value_hash, validate_feature_value

RETURN_LOOKBACK = 63
SECTOR_ETFS = ("XLK", "XLY", "XLC", "XLF", "XLI", "XLE", "XLP", "XLU", "XLV", "XLRE", "XLB")
#: cyclical vs defensive mapping (documented; XLRE treated as rate-sensitive defensive).
CYCLICAL = ("XLK", "XLY", "XLC", "XLF", "XLI", "XLE", "XLB")
DEFENSIVE = ("XLP", "XLU", "XLV", "XLRE")
KNOWN_AT_POLICY = "fetch_time_as_known_at_mvp_non_pit"

#: feature_id -> (value_type, supporting?)
_FEATURES = {
    "sector_dispersion_63d": ("float", False),       # catalogue
    "sector_breadth_positive_63d": ("float", True),
    "cyclical_vs_defensive_63d": ("float", True),
    "tech_vs_market_63d": ("float", True),
    "energy_commodity_confirmation": ("float", True),
}


class SectorBreadthError(Exception):
    pass


def _mean(xs):
    return sum(xs) / len(xs) if xs else None


def breadth_features_from_returns(
    sector_returns: Dict[str, float], spy_return: Optional[float],
    commodity_return: Optional[float],
) -> Dict[str, float]:
    """Pure core: derive breadth features from 63d sector returns (+ SPY, DBC).

    Requires all 11 sector returns to compute dispersion/breadth/cyclical tilt.
    tech_vs_market needs SPY; energy_commodity needs DBC. Returns only the
    features it can compute (others omitted).
    """
    out: Dict[str, float] = {}
    have_all = all(s in sector_returns and sector_returns[s] is not None for s in SECTOR_ETFS)
    if have_all:
        vals = [sector_returns[s] for s in SECTOR_ETFS]
        out["sector_dispersion_63d"] = round(pstdev(vals), 8)
        out["sector_breadth_positive_63d"] = round(sum(1 for v in vals if v > 0) / len(vals), 6)
        cyc = _mean([sector_returns[s] for s in CYCLICAL])
        dfn = _mean([sector_returns[s] for s in DEFENSIVE])
        out["cyclical_vs_defensive_63d"] = round(cyc - dfn, 8)
    xlk = sector_returns.get("XLK")
    if xlk is not None and spy_return is not None:
        out["tech_vs_market_63d"] = round(xlk - spy_return, 8)
    xle = sector_returns.get("XLE")
    if xle is not None and commodity_return is not None:
        if xle > 0 and commodity_return > 0:
            out["energy_commodity_confirmation"] = 1.0
        elif xle < 0 and commodity_return < 0:
            out["energy_commodity_confirmation"] = -1.0
        else:
            out["energy_commodity_confirmation"] = 0.0
    return out


def _load_close_series(lake_root: str, sym: str):
    from .historical_panel import NonVintageSeries  # lazy import to avoid an import cycle
    parts = sorted((Path(lake_root) / "tiingo" / "ohlcv_daily_raw").glob(
        f"tiingo_US_{sym}/*/part.jsonl"))
    if not parts:
        raise SectorBreadthError(f"missing price series {sym}")
    raw = read_jsonl_rows(str(parts[-1]))
    snap = parts[-1].parent.name
    series = NonVintageSeries("tiingo", sym, [{"date": r["date"], "value": r["close"]} for r in raw])
    series.snapshot_id = snap
    return series


def _emit(fid, value, ref_date, supporting, source_snapshot_id, extra=None):
    value_type = _FEATURES[fid][0]
    version = "0.1.0"
    defn = None
    in_catalogue = False
    try:
        defn = get_feature_definition(fid)
        version = defn.version
        in_catalogue = True
    except KeyError:
        defn = None
    md = {
        "known_at_policy": KNOWN_AT_POLICY, "point_in_time_caveat": True,
        "supporting": supporting, "in_catalogue": in_catalogue,
        "is_trade_signal": False, "uses_regime_classification": False,
        "reference_date": ref_date,
    }
    md.update(extra or {})
    fv = FeatureValue(
        feature_id=fid, instrument_id="tiingo:US:sectors", asof_date=ref_date,
        event_time=f"{ref_date}T00:00:00+00:00", known_at=known_at_for("tiingo", ref_date),
        value=value, value_type=value_type, source_snapshot_id=source_snapshot_id,
        feature_version=version, metadata=md,
    )
    fv.content_hash = compute_feature_value_hash(fv)
    validate_feature_value(fv, defn)
    return fv


def compute_sector_breadth_features(
    lake_root: str = "data/lake", asof_date: Optional[str] = None,
    output_path: Optional[str] = None,
) -> dict:
    """Compute the latest sector breadth features (read-only, no-lookahead gate)."""
    from datetime import date
    series = {s: _load_close_series(lake_root, s) for s in SECTOR_ETFS}
    series["SPY"] = _load_close_series(lake_root, "SPY")
    series["DBC"] = _load_close_series(lake_root, "DBC")
    if asof_date is None:
        asof_date = min(s.dates[-1] for s in series.values())
    t = date.fromisoformat(asof_date)

    sector_returns = {s: series[s].log_return(t, RETURN_LOOKBACK) for s in SECTOR_ETFS}
    spy_ret = series["SPY"].log_return(t, RETURN_LOOKBACK)
    dbc_ret = series["DBC"].log_return(t, RETURN_LOOKBACK)
    feats = breadth_features_from_returns(sector_returns, spy_ret, dbc_ret)
    snap_ids = "+".join(sorted({series[s].snapshot_id for s in SECTOR_ETFS}))

    values: List[FeatureValue] = []
    # per-sector returns (supporting)
    for s in SECTOR_ETFS:
        r = sector_returns[s]
        if r is None:
            continue
        fid = f"{s.lower()}_return_63d"
        _FEATURES.setdefault(fid, ("float", True))
        values.append(_emit(fid, round(r, 8), asof_date, True, series[s].snapshot_id,
                            extra={"symbol": s, "lookback_days": RETURN_LOOKBACK}))
    for fid, val in feats.items():
        values.append(_emit(fid, val, asof_date, _FEATURES[fid][1], snap_ids))

    artefact = None
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl_rows(str(p), values)
        artefact = str(p)

    latest = {v.feature_id: {"value": v.value, "supporting": v.metadata["supporting"],
                             "reference_date": v.asof_date} for v in values}
    return {
        "step": "89", "asof_date": asof_date, "n_feature_values": len(values),
        "sector_etfs": list(SECTOR_ETFS), "feature_ids": [v.feature_id for v in values],
        "latest": latest, "cyclical": list(CYCLICAL), "defensive": list(DEFENSIVE),
        "is_trade_signal": False, "uses_regime_classification": False,
        "uses_strategy": False, "uses_backtest": False, "feature_artifact_path": artefact,
    }
