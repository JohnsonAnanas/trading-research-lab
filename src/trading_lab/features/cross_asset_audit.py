"""Independent audit of the Step-61 cross-asset features.

Re-derives every 63-day return, relative, the commodity alias and the SPY/QQQ
SMA200 booleans with a **second, manual implementation** (plain list indexing —
it deliberately imports neither ``calculators.py`` nor the regime monitor) and
compares them to the Step-61 outputs. Checks lineage (``source_snapshot_id``),
the ``known_at`` caveat, and no-lookahead on the emitted artefact.

Read-only over the lake. **No fetch, no token, no regime, no signal, no strategy,
no backtest.**
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from ..data.contracts import parse_iso_datetime
from ..data.lake import read_jsonl_rows
from .lake_loader import load_manifest_index

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
RETURN_TOLERANCE = 1e-8
SMA_TOLERANCE = 1e-6
EXPECTED_KNOWN_AT_POLICY = "fetch_time_as_known_at_mvp_non_pit"

RETURN_FEATURES = {
    "spy_return_63d": "SPY", "qqq_return_63d": "QQQ", "rsp_return_63d": "RSP",
    "hyg_return_63d": "HYG", "tlt_return_63d": "TLT", "shy_return_63d": "SHY",
    "dbc_return_63d": "DBC",
}
RELATIVE_FEATURES = {
    "qqq_spy_relative_63d": ("QQQ", "SPY"),
    "rsp_spy_relative_63d": ("RSP", "SPY"),
    "hyg_tlt_relative_63d": ("HYG", "TLT"),
    "shy_spy_relative_63d": ("SHY", "SPY"),
}
ALIAS_FEATURES = {"commodity_return_63d": "DBC"}  # == dbc_return_63d
SMA_BOOL_FEATURES = {"spy_price_above_sma200": "SPY", "qqq_price_above_sma200": "QQQ"}


class CrossAssetAuditError(Exception):
    """Raised when the audit cannot proceed."""


@dataclass
class CrossAssetFeatureAuditCheck:
    feature_id: str
    status: str
    manual_value: object
    step61_value: object
    delta: object
    tolerance: object
    details: str = ""

    def to_dict(self) -> dict:
        return dict(self.__dict__)


@dataclass
class CrossAssetFeatureAuditResult:
    overall_status: str
    asof_date: str
    reference_bar_date: str
    checks: List[CrossAssetFeatureAuditCheck] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# Independent manual re-implementations (NO calculators.py)
# --------------------------------------------------------------------------- #
def _sorted(rows: List[dict]) -> List[dict]:
    return sorted(rows, key=lambda r: r["date"])


def _ref_index(rows_sorted: List[dict], reference_bar_date: str) -> int:
    for i, r in enumerate(rows_sorted):
        if r["date"] == reference_bar_date:
            return i
    raise CrossAssetAuditError(f"reference_bar_date {reference_bar_date!r} not in rows")


def manual_log_return(rows: List[dict], reference_bar_date: str, lookback_days: int) -> float:
    s = _sorted(rows)
    i = _ref_index(s, reference_bar_date)
    if i - lookback_days < 0:
        raise CrossAssetAuditError("insufficient history for manual log return")
    c_ref, c_lb = float(s[i]["close"]), float(s[i - lookback_days]["close"])
    if c_ref <= 0 or c_lb <= 0:
        raise CrossAssetAuditError("non-positive close")
    return math.log(c_ref / c_lb)


def manual_sma(rows: List[dict], reference_bar_date: str, window_days: int,
               exclude_current: bool = True) -> float:
    s = _sorted(rows)
    i = _ref_index(s, reference_bar_date)
    window = s[i - window_days:i] if exclude_current else s[i - window_days + 1:i + 1]
    if len(window) < window_days:
        raise CrossAssetAuditError("insufficient history for manual SMA")
    return sum(float(r["close"]) for r in window) / len(window)


def manual_relative(left_value: float, right_value: float) -> float:
    return left_value - right_value


# --------------------------------------------------------------------------- #
# Audit
# --------------------------------------------------------------------------- #
def _status(value_ok: bool, snap_ok: bool, non_pit_documented: bool) -> str:
    if not value_ok or not snap_ok or not non_pit_documented:
        return FAIL
    return WARN if non_pit_documented else PASS


def audit_cross_asset_features(
    manifest_path: str, latest_path: str, quality_audit_path: Optional[str] = None
) -> dict:
    """Independently re-derive and verify the Step-61 cross-asset features."""
    with open(latest_path, "r", encoding="utf-8") as fh:
        latest = json.load(fh)
    index = load_manifest_index(manifest_path)

    asof_date = latest["asof_date"]
    ref_date = latest["reference_bar_date"]
    known_at_policy = latest.get("known_at_policy", "")
    non_pit_documented = known_at_policy == EXPECTED_KNOWN_AT_POLICY and bool(
        latest.get("point_in_time_caveat")
    )
    lat = latest["latest"]

    # load rows once per referenced symbol
    symbols = sorted({s for f in lat.values() for s in f["source_symbols"]})
    rows_by_symbol: Dict[str, List[dict]] = {}
    for sym in symbols:
        if sym not in index:
            raise CrossAssetAuditError(f"symbol {sym} missing from manifest")
        rows_by_symbol[sym] = read_jsonl_rows(index[sym]["lake_path"])

    manual_returns = {
        sym: manual_log_return(rows_by_symbol[sym], ref_date, 63) for sym in symbols
    }

    checks: List[CrossAssetFeatureAuditCheck] = []
    recalc_rows: List[dict] = []

    def _snap_for(sym: str) -> str:
        return index[sym]["snapshot_id"]

    def _record(feature_id, family, manual_value, step_value, delta, tol, status,
                source_symbols, lookback_start="", window_start="", window_end="",
                n_rows_used="", snap_expected="", snap_actual="", notes=""):
        recalc_rows.append({
            "feature_id": feature_id, "family": family, "manual_value": manual_value,
            "step61_value": step_value, "delta": delta, "tolerance": tol, "status": status,
            "source_symbols": "|".join(source_symbols), "reference_bar_date": ref_date,
            "lookback_start_date": lookback_start, "window_start_date": window_start,
            "window_end_date": window_end, "n_rows_used": n_rows_used,
            "source_snapshot_id_expected": snap_expected, "source_snapshot_id_actual": snap_actual,
            "known_at_policy": known_at_policy, "notes": notes,
        })

    # --- raw returns ------------------------------------------------------- #
    for fid, sym in RETURN_FEATURES.items():
        if fid not in lat:
            continue
        manual = manual_returns[sym]
        step = float(lat[fid]["value"])
        delta = abs(manual - step)
        value_ok = delta <= RETURN_TOLERANCE
        snap_exp, snap_act = _snap_for(sym), lat[fid]["source_snapshot_id"]
        snap_ok = snap_exp == snap_act
        st = _status(value_ok, snap_ok, non_pit_documented)
        checks.append(CrossAssetFeatureAuditCheck(fid, st, round(manual, 10), step, delta,
                                                  RETURN_TOLERANCE,
                                                  f"snap_ok={snap_ok}; caveat={non_pit_documented}"))
        s = _sorted(rows_by_symbol[sym])
        i = _ref_index(s, ref_date)
        _record(fid, "price_trend", round(manual, 10), step, delta, RETURN_TOLERANCE, st, [sym],
                lookback_start=s[i - 63]["date"], n_rows_used=2,
                snap_expected=snap_exp, snap_actual=snap_act,
                notes="ln(close[ref]/close[ref-63])")

    # --- relatives --------------------------------------------------------- #
    for fid, (left, right) in RELATIVE_FEATURES.items():
        if fid not in lat:
            continue
        manual = manual_relative(manual_returns[left], manual_returns[right])
        step = float(lat[fid]["value"])
        delta = abs(manual - step)
        value_ok = delta <= RETURN_TOLERANCE
        snap_exp = f"{_snap_for(left)}+{_snap_for(right)}"
        snap_act = lat[fid]["source_snapshot_id"]
        snap_ok = snap_exp == snap_act
        st = _status(value_ok, snap_ok, non_pit_documented)
        fam = lat[fid].get("family", "")
        checks.append(CrossAssetFeatureAuditCheck(fid, st, round(manual, 10), step, delta,
                                                  RETURN_TOLERANCE,
                                                  f"{left}-{right}; snap_ok={snap_ok}"))
        _record(fid, fam, round(manual, 10), step, delta, RETURN_TOLERANCE, st, [left, right],
                snap_expected=snap_exp, snap_actual=snap_act,
                notes=f"{left.lower()}_return_63d - {right.lower()}_return_63d")

    # --- commodity alias (== dbc_return_63d) ------------------------------- #
    for fid, sym in ALIAS_FEATURES.items():
        if fid not in lat:
            continue
        manual = manual_returns[sym]
        step = float(lat[fid]["value"])
        delta = abs(manual - step)
        alias_ok = True
        if "dbc_return_63d" in lat:
            alias_ok = abs(float(lat[fid]["value"]) - float(lat["dbc_return_63d"]["value"])) <= RETURN_TOLERANCE
        value_ok = (delta <= RETURN_TOLERANCE) and alias_ok
        snap_exp, snap_act = _snap_for(sym), lat[fid]["source_snapshot_id"]
        snap_ok = snap_exp == snap_act
        st = _status(value_ok, snap_ok, non_pit_documented)
        checks.append(CrossAssetFeatureAuditCheck(fid, st, round(manual, 10), step, delta,
                                                  RETURN_TOLERANCE,
                                                  f"alias_of=dbc_return_63d; alias_ok={alias_ok}"))
        _record(fid, lat[fid].get("family", "inflation"), round(manual, 10), step, delta,
                RETURN_TOLERANCE, st, [sym], snap_expected=snap_exp, snap_actual=snap_act,
                notes="alias of dbc_return_63d (ln(DBC[t]/DBC[t-63]))")

    # --- SMA200 booleans --------------------------------------------------- #
    for fid, sym in SMA_BOOL_FEATURES.items():
        if fid not in lat:
            continue
        s = _sorted(rows_by_symbol[sym])
        i = _ref_index(s, ref_date)
        sma = manual_sma(rows_by_symbol[sym], ref_date, 200, exclude_current=True)
        manual_above = float(s[i]["close"]) > sma
        step_above = bool(lat[fid]["value"])
        value_ok = manual_above == step_above
        snap_exp, snap_act = _snap_for(sym), lat[fid]["source_snapshot_id"]
        snap_ok = snap_exp == snap_act
        st = _status(value_ok, snap_ok, non_pit_documented)
        checks.append(CrossAssetFeatureAuditCheck(fid, st, manual_above, step_above,
                                                  0 if value_ok else 1, "exact",
                                                  f"sma200(manual)={round(sma,6)}; current bar excluded"))
        _record(fid, "price_trend", manual_above, step_above, 0 if value_ok else 1, "exact", st,
                [sym], window_start=s[i - 200]["date"], window_end=s[i - 1]["date"],
                n_rows_used=200, snap_expected=snap_exp, snap_actual=snap_act,
                notes="close[ref] > SMA200(manual); current bar excluded")

    # --- no-lookahead over artefact (if present) --------------------------- #
    artifact = latest.get("feature_artifact_path")
    no_lookahead_passed, no_lookahead_note, checked = True, "artifact absent (latest JSON used)", 0
    if artifact and Path(artifact).exists():
        checked, violations = _no_lookahead(artifact, asof_date)
        no_lookahead_passed = not violations
        no_lookahead_note = "clean" if not violations else "; ".join(violations)

    statuses = [c.status for c in checks]
    if FAIL in statuses or not no_lookahead_passed:
        overall = FAIL
    elif WARN in statuses:
        overall = WARN
    else:
        overall = PASS

    n_pass = sum(1 for c in checks if c.status == PASS)
    n_warn = sum(1 for c in checks if c.status == WARN)
    n_fail = sum(1 for c in checks if c.status == FAIL)
    return {
        "step": "62",
        "overall_status": overall,
        "asof_date": asof_date,
        "reference_bar_date": ref_date,
        "n_features": len(checks),
        "n_pass": n_pass, "n_warn": n_warn, "n_fail": n_fail,
        "known_at_policy": known_at_policy,
        "non_pit_documented": non_pit_documented,
        "no_lookahead_passed": no_lookahead_passed,
        "no_lookahead_note": no_lookahead_note,
        "no_lookahead_values_checked": checked,
        "checks": [c.to_dict() for c in checks],
        "recalc_rows": recalc_rows,
        "warnings": [c.feature_id for c in checks if c.status == WARN],
        "errors": [c.feature_id for c in checks if c.status == FAIL],
        "no_regime": True, "no_signal": True, "no_strategy": True, "no_backtest": True,
    }


def _no_lookahead(artifact_path: str, asof_date: str):
    violations: List[str] = []
    rows = read_jsonl_rows(artifact_path)
    asof = parse_iso_datetime(f"{asof_date}T23:59:59+00:00")
    for fv in rows:
        oid = fv.get("feature_id")
        kn, ev = parse_iso_datetime(fv["known_at"]), parse_iso_datetime(fv["event_time"])
        if kn > asof:
            violations.append(f"{oid}: known_at after asof")
        if ev > asof:
            violations.append(f"{oid}: event_time after asof")
        if kn < ev:
            violations.append(f"{oid}: known_at before event_time")
        if not fv.get("source_snapshot_id"):
            violations.append(f"{oid}: missing source_snapshot_id")
    return len(rows), violations
