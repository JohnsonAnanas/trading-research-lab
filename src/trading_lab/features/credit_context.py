"""Long-history credit CONTEXT via price proxy (Step 93).

The PIT credit truth is HY/IG OAS (ALFRED vintages), but it only starts 2023-06.
This module adds a **price-based credit-risk-appetite proxy** from HYG/TLT/SHY
(available 2020+), used **only as labelled context** — it **never** replaces HY OAS
and every value carries ``credit_proxy_price_based=true`` / ``not_oas_pit=true``.

**Read-only numbers only — NO regime, NO signal, NO strategy, NO backtest, NO
fetch, NO token.** Does not import the regime monitor.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from ..data.known_at_policy import known_at_for
from ..data.lake import read_jsonl_rows, write_jsonl_rows
from .contracts import FeatureValue
from .definitions import get_feature_definition
from .validation import compute_feature_value_hash, validate_feature_value

RET_63, RET_126 = 63, 126
KNOWN_AT_POLICY = "fetch_time_as_known_at_mvp_non_pit"

#: feature_id -> (value_type, supporting?). hyg_tlt_relative_63d is a catalogue relative.
_FEATURES = {
    "hyg_tlt_relative_63d": ("float", False),
    "hyg_tlt_relative_126d": ("float", True),
    "hyg_drawdown": ("float", True),
    "hyg_vs_shy_relative": ("float", True),
}


class CreditContextError(Exception):
    pass


def credit_proxy_features(
    hyg_ret_63, tlt_ret_63, hyg_ret_126, tlt_ret_126, shy_ret_63, hyg_drawdown,
) -> Dict[str, float]:
    """Pure core: assemble the 4 credit-proxy features from precomputed inputs.

    Returns only the features whose inputs are all available (None-safe).
    """
    out: Dict[str, float] = {}
    if hyg_ret_63 is not None and tlt_ret_63 is not None:
        out["hyg_tlt_relative_63d"] = round(hyg_ret_63 - tlt_ret_63, 8)
    if hyg_ret_126 is not None and tlt_ret_126 is not None:
        out["hyg_tlt_relative_126d"] = round(hyg_ret_126 - tlt_ret_126, 8)
    if hyg_ret_63 is not None and shy_ret_63 is not None:
        out["hyg_vs_shy_relative"] = round(hyg_ret_63 - shy_ret_63, 8)
    if hyg_drawdown is not None:
        out["hyg_drawdown"] = round(hyg_drawdown, 8)
    return out


def _load(lake_root, sym):
    from .historical_panel import NonVintageSeries  # lazy import to avoid a cycle
    parts = sorted((Path(lake_root) / "tiingo" / "ohlcv_daily_raw").glob(f"tiingo_US_{sym}/*/part.jsonl"))
    if not parts:
        raise CreditContextError(f"missing {sym}")
    raw = read_jsonl_rows(str(parts[-1]))
    s = NonVintageSeries("tiingo", sym, [{"date": r["date"], "value": r["close"]} for r in raw])
    s.snapshot_id = parts[-1].parent.name
    return s


def _emit(fid, value, ref_date, supporting, snap):
    version, defn, in_cat = "0.1.0", None, False
    try:
        defn = get_feature_definition(fid)
        version, in_cat = defn.version, True
    except KeyError:
        defn = None
    md = {
        "known_at_policy": KNOWN_AT_POLICY, "point_in_time_caveat": True,
        "credit_proxy_price_based": True, "not_oas_pit": True,
        "supporting": supporting, "in_catalogue": in_cat,
        "is_trade_signal": False, "uses_regime_classification": False, "reference_date": ref_date,
    }
    fv = FeatureValue(
        feature_id=fid, instrument_id="tiingo:US:credit_proxy", asof_date=ref_date,
        event_time=f"{ref_date}T00:00:00+00:00", known_at=known_at_for("tiingo", ref_date),
        value=value, value_type=_FEATURES[fid][0], source_snapshot_id=snap,
        feature_version=version, metadata=md,
    )
    fv.content_hash = compute_feature_value_hash(fv)
    validate_feature_value(fv, defn)
    return fv


def compute_credit_context_features(
    lake_root: str = "data/lake", asof_date: Optional[str] = None, output_path: Optional[str] = None,
) -> dict:
    """Latest credit-proxy context (read-only, no-lookahead gate). NEVER replaces OAS."""
    from datetime import date
    hyg, tlt, shy = _load(lake_root, "HYG"), _load(lake_root, "TLT"), _load(lake_root, "SHY")
    if asof_date is None:
        asof_date = min(hyg.dates[-1], tlt.dates[-1], shy.dates[-1])
    t = date.fromisoformat(asof_date)
    feats = credit_proxy_features(
        hyg.log_return(t, RET_63), tlt.log_return(t, RET_63),
        hyg.log_return(t, RET_126), tlt.log_return(t, RET_126),
        shy.log_return(t, RET_63), hyg.drawdown(t),
    )
    snap = "+".join(sorted({hyg.snapshot_id, tlt.snapshot_id, shy.snapshot_id}))
    values: List[FeatureValue] = [
        _emit(fid, val, asof_date, _FEATURES[fid][1], snap) for fid, val in feats.items()
    ]
    artefact = None
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl_rows(str(p), values)
        artefact = str(p)
    latest = {v.feature_id: {"value": v.value, "credit_proxy_price_based": True,
                             "not_oas_pit": True, "reference_date": v.asof_date} for v in values}
    return {
        "step": "93", "asof_date": asof_date, "n_feature_values": len(values),
        "feature_ids": [v.feature_id for v in values], "latest": latest,
        "credit_proxy_price_based": True, "not_oas_pit": True,
        "is_trade_signal": False, "uses_regime_classification": False,
        "uses_strategy": False, "uses_backtest": False, "feature_artifact_path": artefact,
    }
