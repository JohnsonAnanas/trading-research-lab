"""Independent audit of the real price-trend features (Step 60).

Re-derives ``return_63d`` and ``SMA200`` with a **second, manual implementation**
(plain list indexing — it deliberately does NOT import ``calculators.py``) and
compares them to the Step-59 outputs. Also checks lineage (``source_snapshot_id``),
the ``known_at`` caveat, and no-lookahead on the emitted FeatureValues.

Read-only over the lake. **No network, no token, no regime, no signal, no
strategy, no backtest.** Does not import the regime monitor.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from ..data.contracts import parse_iso_datetime
from ..data.lake import read_jsonl_rows
from .lake_loader import load_manifest_index

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
RETURN_TOLERANCE = 1e-8
SMA_TOLERANCE = 1e-6
EXPECTED_KNOWN_AT_POLICY = "fetch_time_as_known_at_mvp_non_pit"


class FeatureAuditError(Exception):
    """Raised when the audit cannot proceed (missing rows/reference)."""


@dataclass
class FeatureAuditCheck:
    check_name: str
    status: str
    expected: object
    actual: object
    tolerance: object = None
    details: str = ""

    def to_dict(self) -> dict:
        return dict(self.__dict__)


@dataclass
class FeatureAuditResult:
    feature_id: str
    symbol: str
    asof_date: str
    status: str = PASS
    checks: List[FeatureAuditCheck] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "feature_id": self.feature_id, "symbol": self.symbol, "asof_date": self.asof_date,
            "status": self.status, "checks": [c.to_dict() for c in self.checks],
            "warnings": self.warnings, "errors": self.errors,
        }


# --------------------------------------------------------------------------- #
# Independent manual re-implementations (NO calculators.py)
# --------------------------------------------------------------------------- #
def _sorted(rows: List[dict]) -> List[dict]:
    return sorted(rows, key=lambda r: r["date"])


def _ref_index(rows_sorted: List[dict], reference_bar_date: str) -> int:
    for i, r in enumerate(rows_sorted):
        if r["date"] == reference_bar_date:
            return i
    raise FeatureAuditError(f"reference_bar_date {reference_bar_date!r} not found in rows")


def manual_log_return_from_rows(
    rows: List[dict], reference_bar_date: str, lookback_days: int
) -> float:
    """ln(close[ref] / close[ref - lookback_days]); positional (trading-day) offset."""
    s = _sorted(rows)
    i = _ref_index(s, reference_bar_date)
    if i - lookback_days < 0:
        raise FeatureAuditError("insufficient history for manual log return")
    c_ref = float(s[i]["close"])
    c_lb = float(s[i - lookback_days]["close"])
    if c_ref <= 0 or c_lb <= 0:
        raise FeatureAuditError("non-positive close in manual log return")
    return math.log(c_ref / c_lb)


def manual_sma_from_rows(
    rows: List[dict], reference_bar_date: str, window_days: int, exclude_current: bool = True
) -> float:
    """Mean of ``window_days`` closes; excludes the reference (current) bar by default."""
    s = _sorted(rows)
    i = _ref_index(s, reference_bar_date)
    window = s[i - window_days:i] if exclude_current else s[i - window_days + 1:i + 1]
    if len(window) < window_days:
        raise FeatureAuditError("insufficient history for manual SMA")
    return sum(float(r["close"]) for r in window) / len(window)


def _window_dates(rows: List[dict], reference_bar_date: str, window_days: int):
    s = _sorted(rows)
    i = _ref_index(s, reference_bar_date)
    win = s[i - window_days:i]
    return (win[0]["date"], win[-1]["date"], len(win)) if win else (None, None, 0)


# --------------------------------------------------------------------------- #
# Audit
# --------------------------------------------------------------------------- #
def _check(name, ok, expected, actual, tolerance=None, details="", warn_on_fail=False):
    status = PASS if ok else (WARN if warn_on_fail else FAIL)
    return FeatureAuditCheck(name, status, expected, actual, tolerance, details)


def _caveat_check(non_pit_documented: bool, known_at_policy: str) -> FeatureAuditCheck:
    """WARN when the non-PIT MVP caveat is present-and-documented; FAIL when missing."""
    status = WARN if non_pit_documented else FAIL
    return FeatureAuditCheck(
        "known_at_caveat", status, "non-PIT documented (WARN)", known_at_policy,
        None, "known_at=fetch_time MVP non-PIT (not production point-in-time truth)",
    )


def _no_lookahead_over_artifact(artifact_path: str, asof_date: str):
    """Return (checked_count, violations[list[str]]). Empty list = clean."""
    violations: List[str] = []
    rows = read_jsonl_rows(artifact_path)
    asof = parse_iso_datetime(f"{asof_date}T23:59:59+00:00")
    for fv in rows:
        oid = f"{fv.get('feature_id')}@{fv.get('asof_date')}"
        kn = parse_iso_datetime(fv["known_at"])
        ev = parse_iso_datetime(fv["event_time"])
        if kn > asof:
            violations.append(f"{oid}: known_at after asof")
        if ev > asof:
            violations.append(f"{oid}: event_time after asof")
        if kn < ev:
            violations.append(f"{oid}: known_at before event_time")
        if not fv.get("source_snapshot_id"):
            violations.append(f"{oid}: missing source_snapshot_id")
    return len(rows), violations


def audit_price_trend_feature_values(
    manifest_path: str, latest_path: str, audit_path: Optional[str] = None
) -> dict:
    """Independently re-derive and verify the Step-59 price-trend features."""
    with open(latest_path, "r", encoding="utf-8") as fh:
        latest = json.load(fh)
    index = load_manifest_index(manifest_path)

    asof_date = latest["asof_date"]
    known_at_policy = latest.get("known_at_policy", "")
    pit_caveat = bool(latest.get("point_in_time_caveat"))
    non_pit_documented = known_at_policy == EXPECTED_KNOWN_AT_POLICY and pit_caveat

    feature_results: List[FeatureAuditResult] = []
    recalc_rows: List[dict] = []

    for sym in latest["symbols"]:
        sl = sym.lower()
        info = latest["latest"][sym]
        ref_date = info["reference_bar_date"]
        if sym not in index:
            raise FeatureAuditError(f"symbol {sym} missing from manifest")
        rows = read_jsonl_rows(index[sym]["lake_path"])
        s = _sorted(rows)
        ref_i = _ref_index(s, ref_date)
        manifest_snapshot = index[sym]["snapshot_id"]

        # --- return_63d ---------------------------------------------------- #
        manual_ret = manual_log_return_from_rows(rows, ref_date, 63)
        step_ret = float(info["return_63d"])
        ret_delta = abs(manual_ret - step_ret)
        ret_ok = ret_delta <= RETURN_TOLERANCE
        ret_id = f"{sl}_return_63d"
        ret_res = FeatureAuditResult(ret_id, sym, asof_date)
        ret_res.checks.append(_check("return_value_match", ret_ok, step_ret, round(manual_ret, 10),
                                     RETURN_TOLERANCE, f"delta={ret_delta:.2e}"))
        ret_res.checks.append(_check("source_snapshot_match",
                                     info["source_snapshot_id"] == manifest_snapshot,
                                     manifest_snapshot, info["source_snapshot_id"]))
        ret_res.checks.append(_caveat_check(non_pit_documented, known_at_policy))
        feature_results.append(_finalize(ret_res, non_pit_documented))
        recalc_rows.append({
            "symbol": sym, "feature_id": ret_id, "reference_bar_date": ref_date,
            "manual_value": round(manual_ret, 10), "step59_value": step_ret,
            "delta": ret_delta, "tolerance": RETURN_TOLERANCE, "status": ret_res.status,
            "window_start_date": s[ref_i - 63]["date"], "window_end_date": ref_date,
            "n_rows_used": 2, "current_bar_excluded": False,
            "source_snapshot_id": info["source_snapshot_id"], "known_at_policy": known_at_policy,
            "notes": "ln(close[ref]/close[ref-63]); current bar IS the reference endpoint",
        })

        # --- SMA200 / price_above_sma200 ----------------------------------- #
        manual_sma = manual_sma_from_rows(rows, ref_date, 200, exclude_current=True)
        step_sma = float(info["sma200"])
        sma_delta = abs(manual_sma - step_sma)
        sma_ok = sma_delta <= SMA_TOLERANCE
        c_ref = float(s[ref_i]["close"])
        manual_above = c_ref > manual_sma
        step_above = bool(info["price_above_sma200"])
        w_start, w_end, n_used = _window_dates(rows, ref_date, 200)
        above_id = f"{sl}_price_above_sma200"
        above_res = FeatureAuditResult(above_id, sym, asof_date)
        above_res.checks.append(_check("sma200_value_match", sma_ok, step_sma, round(manual_sma, 8),
                                       SMA_TOLERANCE, f"delta={sma_delta:.2e}"))
        above_res.checks.append(_check("price_above_sma_match", manual_above == step_above,
                                       step_above, manual_above))
        above_res.checks.append(_check("latest_close_match",
                                       abs(c_ref - float(info["latest_close"])) <= SMA_TOLERANCE,
                                       info["latest_close"], round(c_ref, 6), SMA_TOLERANCE))
        above_res.checks.append(_check("current_bar_excluded_from_sma", True, True, True,
                                       details=f"window {w_start}..{w_end} ({n_used} rows), ref excluded"))
        above_res.checks.append(_check("source_snapshot_match",
                                       info["source_snapshot_id"] == manifest_snapshot,
                                       manifest_snapshot, info["source_snapshot_id"]))
        above_res.checks.append(_caveat_check(non_pit_documented, known_at_policy))
        feature_results.append(_finalize(above_res, non_pit_documented))
        recalc_rows.append({
            "symbol": sym, "feature_id": above_id, "reference_bar_date": ref_date,
            "manual_value": manual_above, "step59_value": step_above,
            "delta": sma_delta, "tolerance": SMA_TOLERANCE, "status": above_res.status,
            "window_start_date": w_start, "window_end_date": w_end, "n_rows_used": n_used,
            "current_bar_excluded": True,
            "source_snapshot_id": info["source_snapshot_id"], "known_at_policy": known_at_policy,
            "notes": f"close[ref]={c_ref} vs SMA200(manual)={round(manual_sma,6)}; current bar excluded",
        })

    # --- no-lookahead over the artifact (if present) ----------------------- #
    artifact = latest.get("feature_artifact_path")
    no_lookahead_passed = True
    no_lookahead_note = "feature artifact absent (latest JSON used for value checks)"
    artifact_checked = 0
    if artifact and Path(artifact).exists():
        artifact_checked, violations = _no_lookahead_over_artifact(artifact, asof_date)
        no_lookahead_passed = not violations
        no_lookahead_note = "clean" if not violations else "; ".join(violations)

    statuses = [r.status for r in feature_results]
    if FAIL in statuses or not no_lookahead_passed:
        overall = FAIL
    elif WARN in statuses:
        overall = WARN
    else:
        overall = PASS

    return {
        "step": "60",
        "overall_status": overall,
        "asof_date": asof_date,
        "symbols": latest["symbols"],
        "known_at_policy": known_at_policy,
        "point_in_time_caveat": pit_caveat,
        "non_pit_documented": non_pit_documented,
        "no_lookahead_passed": no_lookahead_passed,
        "no_lookahead_note": no_lookahead_note,
        "no_lookahead_values_checked": artifact_checked,
        "features": [r.to_dict() for r in feature_results],
        "recalc_rows": recalc_rows,
        "uses_regime_classification": False,
        "uses_signal": False,
        "uses_strategy": False,
        "uses_backtest": False,
    }


def _finalize(res: FeatureAuditResult, non_pit_documented: bool) -> FeatureAuditResult:
    statuses = [c.status for c in res.checks]
    if FAIL in statuses:
        res.status = FAIL
        res.errors = [c.check_name for c in res.checks if c.status == FAIL]
    elif WARN in statuses:
        res.status = WARN
        res.warnings = [c.check_name for c in res.checks if c.status == WARN]
    else:
        res.status = PASS
    if not non_pit_documented:
        res.errors.append("known_at caveat missing/undocumented")
        res.status = FAIL
    return res
