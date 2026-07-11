"""Real macro / rates / credit / liquidity / vol features (Step 68).

Computes the Step-48 macro/vol features from the fetched lake (FRED latest,
ALFRED vintages, CBOE). **Numbers only — NO regime classification, NO signal, NO
strategy, NO backtest, NO fetch, NO token.** Does not import the regime monitor.

Per-feature provenance/caveats are carried in metadata: FRED latest & CBOE are
``non-PIT`` (known_at = fetch/EOD), ALFRED is PIT (known_at = vintage realtime_start),
HY/IG OAS carry ``limited_history`` (~3y).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from ..data.lake import read_jsonl_rows, write_jsonl_rows
from .contracts import FeatureValue
from .definitions import get_feature_definition
from .units import canonical_unit, to_canonical
from .validation import compute_feature_value_hash, validate_feature_value

NET_LIQ_HISTORY = "alfred PIT; net = WALCL($M) - RRP($B)*1000 - TGA($M), all in $M"
KNOWN_AT_POLICY = {
    "fred": "fred_latest_known_at_release_mvp_non_pit",
    "alfred": "alfred_vintage_known_at_release_time",
    "cboe": "cboe_close_known_at_eod_mvp_non_pit",
}
OAS_HISTORY_START = "2023-06-09"


class MacroVolError(Exception):
    """Raised when a required series is missing or history insufficient."""


def _series(lake_root: str, kind: str, provider: str, series_id: str, vintage: bool):
    """Return (sorted_view, snapshot_id). View = [{date, value, known_at}] (latest vintage)."""
    base = Path(lake_root) / kind / provider
    parts = sorted(base.glob(f"{series_id}/*/part.jsonl"))
    if not parts:
        raise MacroVolError(f"series not found in lake: {kind}/{provider}/{series_id}")
    part = parts[-1]
    rows = read_jsonl_rows(str(part))
    if vintage:
        best: Dict[str, dict] = {}
        for r in rows:
            d = r["date"]
            if d not in best or (r.get("realtime_start") or "") > (best[d].get("realtime_start") or ""):
                best[d] = r
        rows = list(best.values())
    rows = sorted(rows, key=lambda r: r["date"])
    view = [{"date": r["date"], "value": float(r["value"]), "known_at": r["known_at"]} for r in rows]
    return view, part.parent.name


def _last(view):
    return view[-1]


def _nth_back(view, n):
    if len(view) <= n:
        raise MacroVolError(f"insufficient history: need {n + 1} points, have {len(view)}")
    return view[-1 - n]


def _asof(view, target_date):
    elig = [r for r in view if r["date"] <= target_date]
    if not elig:
        raise MacroVolError(f"no observation on/before {target_date}")
    return elig[-1]


def _shift_days(date_str, days):
    from datetime import date, timedelta
    return (date.fromisoformat(date_str) - timedelta(days=days)).isoformat()


def _fv(fid, value, value_type, asof_date, event_date, known_at, provider, source_snapshot_id,
        pit, extra=None):
    defn = get_feature_definition(fid)
    # canonical units (Step 79): OAS percent -> bps; identity for everything else.
    value = to_canonical(fid, value)
    md = {
        "known_at_policy": KNOWN_AT_POLICY[provider],
        "point_in_time_caveat": not pit,
        "source_is_pit_vintage": pit,
        "source_provider": provider,
        "canonical_unit": canonical_unit(fid),
        "is_trade_signal": False,
        "uses_regime_classification": False,
        "reference_date": asof_date,
    }
    md.update(extra or {})
    fv = FeatureValue(
        feature_id=fid, instrument_id=f"{provider}:{fid}", asof_date=asof_date,
        event_time=f"{event_date}T00:00:00+00:00", known_at=known_at, value=value,
        value_type=value_type, source_snapshot_id=source_snapshot_id, feature_version=defn.version,
        metadata=md,
    )
    fv.content_hash = compute_feature_value_hash(fv)
    validate_feature_value(fv, defn)
    return fv


def compute_macro_vol_features(lake_root: str = "data/lake", output_path: Optional[str] = None) -> dict:
    """Compute the 16 macro/vol features from the lake. Read-only; numbers only."""
    # load series
    dgs10, s_dgs10 = _series(lake_root, "macro", "fred", "DGS10", False)
    dgs2, s_dgs2 = _series(lake_root, "macro", "fred", "DGS2", False)
    sofr, s_sofr = _series(lake_root, "macro", "fred", "SOFR", False)
    walcl, s_walcl = _series(lake_root, "macro", "alfred", "WALCL", True)
    rrp, s_rrp = _series(lake_root, "macro", "alfred", "RRPONTSYD", True)
    tga, s_tga = _series(lake_root, "macro", "alfred", "WTREGEN", True)
    nfci, s_nfci = _series(lake_root, "macro", "alfred", "NFCI", True)
    t5yie, s_t5yie = _series(lake_root, "macro", "alfred", "T5YIE", True)
    hy, s_hy = _series(lake_root, "macro", "alfred", "BAMLH0A0HYM2", True)
    ig, s_ig = _series(lake_root, "macro", "alfred", "BAMLC0A0CM", True)
    vix, s_vix = _series(lake_root, "vol", "cboe", "VIX", False)
    vix3m, s_vix3m = _series(lake_root, "vol", "cboe", "VIX3M", False)

    values: List[FeatureValue] = []

    def level(fid, view, provider, snap, pit, extra=None):
        r = _last(view)
        values.append(_fv(fid, round(r["value"], 6), "float", r["date"], r["date"],
                          r["known_at"], provider, snap, pit, extra))

    def change(fid, view, n, provider, snap, pit, extra=None):
        cur, past = _last(view), _nth_back(view, n)
        ex = {"lookback_n": n, "lookback_date": past["date"]}
        ex.update(extra or {})
        values.append(_fv(fid, round(cur["value"] - past["value"], 8), "float", cur["date"],
                          cur["date"], cur["known_at"], provider, snap, pit, ex))

    # rates
    level("dgs10_level", dgs10, "fred", s_dgs10, False)
    level("dgs2_level", dgs2, "fred", s_dgs2, False)
    change("dgs10_change_20d", dgs10, 20, "fred", s_dgs10, False)
    level("sofr_level", sofr, "fred", s_sofr, False)
    # yield curve 10y-2y (common date)
    tgt = min(_last(dgs10)["date"], _last(dgs2)["date"])
    a10, a2 = _asof(dgs10, tgt), _asof(dgs2, tgt)
    values.append(_fv("yield_curve_10y_2y", round(a10["value"] - a2["value"], 6), "float", tgt, tgt,
                      max(a10["known_at"], a2["known_at"]), "fred", f"{s_dgs10}+{s_dgs2}", False,
                      {"formula": "DGS10 - DGS2"}))
    # vol
    level("vix_level", vix, "cboe", s_vix, False)
    change("vix_change_20d", vix, 20, "cboe", s_vix, False)
    tgtv = min(_last(vix)["date"], _last(vix3m)["date"])
    av, av3 = _asof(vix, tgtv), _asof(vix3m, tgtv)
    values.append(_fv("vix_term_structure_slope", round(av3["value"] / av["value"] - 1.0, 6), "float",
                      tgtv, tgtv, max(av["known_at"], av3["known_at"]), "cboe", f"{s_vix}+{s_vix3m}",
                      False, {"formula": "VIX3M/VIX - 1"}))
    # liquidity (net = WALCL - RRP*1000 - TGA, all in $M)
    def net_liq_at(target):
        w, rr, tg = _asof(walcl, target), _asof(rrp, target), _asof(tga, target)
        val = w["value"] - rr["value"] * 1000.0 - tg["value"]
        kn = max(w["known_at"], rr["known_at"], tg["known_at"])
        return val, kn
    nl_target = min(_last(walcl)["date"], _last(rrp)["date"], _last(tga)["date"])
    nl_val, nl_kn = net_liq_at(nl_target)
    values.append(_fv("net_liquidity_walcl_rrp_tga", round(nl_val, 2), "float", nl_target, nl_target,
                      nl_kn, "alfred", f"{s_walcl}+{s_rrp}+{s_tga}", True, {"units": "USD millions"}))
    nl_4w_val, _ = net_liq_at(_shift_days(nl_target, 28))
    values.append(_fv("net_liquidity_change_4w", round(nl_val - nl_4w_val, 2), "float", nl_target,
                      nl_target, nl_kn, "alfred", f"{s_walcl}+{s_rrp}+{s_tga}", True,
                      {"window": "28d", "window_start": _shift_days(nl_target, 28), "units": "USD millions"}))
    # conditions / inflation
    level("financial_conditions_nfci", nfci, "alfred", s_nfci, True)
    level("breakeven_5y", t5yie, "alfred", s_t5yie, True)
    change("breakeven_5y_change_63d", t5yie, 63, "alfred", s_t5yie, True)
    # credit (limited history)
    oas_extra = {"limited_history": True, "history_start": OAS_HISTORY_START}
    level("hy_oas_level", hy, "alfred", s_hy, True, oas_extra)
    change("hy_oas_change_20d", hy, 20, "alfred", s_hy, True, oas_extra)
    change("ig_oas_change_20d", ig, 20, "alfred", s_ig, True, oas_extra)

    artefact = None
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl_rows(str(p), values)
        artefact = str(p)

    latest = {
        v.feature_id: {
            "value": v.value, "value_type": v.value_type, "reference_date": v.asof_date,
            "known_at": v.known_at, "source_provider": v.metadata["source_provider"],
            "point_in_time_caveat": v.metadata["point_in_time_caveat"],
            "limited_history": v.metadata.get("limited_history", False),
            "source_snapshot_id": v.source_snapshot_id,
        } for v in values
    }
    return {
        "step": "68", "n_feature_values": len(values),
        "feature_ids": [v.feature_id for v in values],
        "panel_asof_max": max(v.asof_date for v in values),
        "latest": latest,
        "is_trade_signal": False, "uses_regime_classification": False,
        "uses_strategy": False, "uses_backtest": False,
        "feature_artifact_path": artefact,
    }
