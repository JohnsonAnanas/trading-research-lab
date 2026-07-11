"""Independent audit of the Step-68 macro/vol features.

A **second implementation** (own loaders + manual formulas; does NOT import
``macro_vol`` or ``calculators``) that re-derives every macro/vol feature from the
lake and compares to the Step-68 outputs. Verifies units (net liquidity),
lineage, known_at, and the non-PIT/limited-history caveats. Read-only, no network,
no key, no regime/signal.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional

from ..data.lake import read_jsonl_rows
from .units import to_canonical

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
TOL_LEVEL = 1e-6
TOL_CHANGE = 1e-6
TOL_NETLIQ = 1e-2


class MacroVolAuditError(Exception):
    pass


@dataclass
class MVAuditCheck:
    feature_id: str
    status: str
    manual_value: object
    step68_value: object
    delta: object
    tolerance: object
    details: str = ""

    def to_dict(self):
        return dict(self.__dict__)


def _view(lake_root, kind, provider, series_id, vintage):
    parts = sorted((Path(lake_root) / kind / provider).glob(f"{series_id}/*/part.jsonl"))
    if not parts:
        raise MacroVolAuditError(f"missing series {series_id}")
    rows = read_jsonl_rows(str(parts[-1]))
    if vintage:
        best: Dict[str, dict] = {}
        for r in rows:
            d = r["date"]
            if d not in best or (r.get("realtime_start") or "") > (best[d].get("realtime_start") or ""):
                best[d] = r
        rows = list(best.values())
    return sorted([{"date": r["date"], "value": float(r["value"])} for r in rows], key=lambda r: r["date"])


def _last(v):
    return v[-1]["value"]


def _nth_back(v, n):
    if len(v) <= n:
        raise MacroVolAuditError("insufficient history")
    return v[-1 - n]["value"]


def _asof(v, target):
    elig = [r for r in v if r["date"] <= target]
    if not elig:
        raise MacroVolAuditError(f"no obs <= {target}")
    return elig[-1]["value"]


def audit_macro_vol_features(latest_path: str, lake_root: str = "data/lake") -> dict:
    with open(latest_path, "r", encoding="utf-8") as fh:
        step = json.load(fh)
    lat = step["latest"]

    dgs10 = _view(lake_root, "macro", "fred", "DGS10", False)
    dgs2 = _view(lake_root, "macro", "fred", "DGS2", False)
    sofr = _view(lake_root, "macro", "fred", "SOFR", False)
    walcl = _view(lake_root, "macro", "alfred", "WALCL", True)
    rrp = _view(lake_root, "macro", "alfred", "RRPONTSYD", True)
    tga = _view(lake_root, "macro", "alfred", "WTREGEN", True)
    nfci = _view(lake_root, "macro", "alfred", "NFCI", True)
    t5yie = _view(lake_root, "macro", "alfred", "T5YIE", True)
    hy = _view(lake_root, "macro", "alfred", "BAMLH0A0HYM2", True)
    ig = _view(lake_root, "macro", "alfred", "BAMLC0A0CM", True)
    vix = _view(lake_root, "vol", "cboe", "VIX", False)
    vix3m = _view(lake_root, "vol", "cboe", "VIX3M", False)

    def netliq_at(target):
        return _asof(walcl, target) - _asof(rrp, target) * 1000.0 - _asof(tga, target)

    nl_target = min(walcl[-1]["date"], rrp[-1]["date"], tga[-1]["date"])
    yc_target = min(dgs10[-1]["date"], dgs2[-1]["date"])
    vs_target = min(vix[-1]["date"], vix3m[-1]["date"])

    manual = {
        "dgs10_level": (_last(dgs10), TOL_LEVEL),
        "dgs2_level": (_last(dgs2), TOL_LEVEL),
        "sofr_level": (_last(sofr), TOL_LEVEL),
        "yield_curve_10y_2y": (_asof(dgs10, yc_target) - _asof(dgs2, yc_target), TOL_LEVEL),
        "dgs10_change_20d": (_last(dgs10) - _nth_back(dgs10, 20), TOL_CHANGE),
        "vix_level": (_last(vix), TOL_LEVEL),
        "vix_change_20d": (_last(vix) - _nth_back(vix, 20), TOL_CHANGE),
        "vix_term_structure_slope": (_asof(vix3m, vs_target) / _asof(vix, vs_target) - 1.0, TOL_LEVEL),
        "net_liquidity_walcl_rrp_tga": (netliq_at(nl_target), TOL_NETLIQ),
        "net_liquidity_change_4w": (netliq_at(nl_target) - netliq_at(
            (date.fromisoformat(nl_target) - timedelta(days=28)).isoformat()), TOL_NETLIQ),
        "financial_conditions_nfci": (_last(nfci), TOL_LEVEL),
        "breakeven_5y": (_last(t5yie), TOL_LEVEL),
        "breakeven_5y_change_63d": (_last(t5yie) - _nth_back(t5yie, 63), TOL_CHANGE),
        # canonical units (Step 79): OAS recomputed in bps to match the step-68 emitter
        "hy_oas_level": (to_canonical("hy_oas_level", _last(hy)), TOL_LEVEL),
        "hy_oas_change_20d": (to_canonical("hy_oas_change_20d", _last(hy) - _nth_back(hy, 20)), TOL_CHANGE),
        "ig_oas_change_20d": (to_canonical("ig_oas_change_20d", _last(ig) - _nth_back(ig, 20)), TOL_CHANGE),
    }

    checks: List[MVAuditCheck] = []
    recalc_rows: List[dict] = []
    for fid, (mval, tol) in manual.items():
        info = lat.get(fid)
        if info is None:
            checks.append(MVAuditCheck(fid, FAIL, round(mval, 8), None, None, tol, "missing in step68"))
            continue
        step_val = float(info["value"])
        delta = abs(mval - step_val)
        value_ok = delta <= tol
        lineage_ok = bool(info.get("source_snapshot_id")) and bool(info.get("known_at"))
        non_pit = info.get("point_in_time_caveat", False)
        limited = info.get("limited_history", False)
        if not value_ok or not lineage_ok:
            status = FAIL
        elif non_pit or limited:
            status = WARN
        else:
            status = PASS
        checks.append(MVAuditCheck(fid, status, round(mval, 8), step_val, delta, tol,
                                   f"non_pit={non_pit} limited={limited} lineage_ok={lineage_ok}"))
        recalc_rows.append({"feature_id": fid, "manual_value": round(mval, 8), "step68_value": step_val,
                            "delta": delta, "tolerance": tol, "status": status,
                            "non_pit": non_pit, "limited_history": limited,
                            "reference_date": info.get("reference_date"),
                            "source_provider": info.get("source_provider"),
                            "source_snapshot_id": info.get("source_snapshot_id")})

    n_fail = sum(1 for c in checks if c.status == FAIL)
    n_warn = sum(1 for c in checks if c.status == WARN)
    n_pass = sum(1 for c in checks if c.status == PASS)
    overall = FAIL if n_fail else (WARN if n_warn else PASS)
    return {
        "step": "69", "overall_status": overall, "n_features": len(checks),
        "n_pass": n_pass, "n_warn": n_warn, "n_fail": n_fail,
        "checks": [c.to_dict() for c in checks], "recalc_rows": recalc_rows,
        "no_regime": True, "no_signal": True, "no_strategy": True, "no_backtest": True,
    }
