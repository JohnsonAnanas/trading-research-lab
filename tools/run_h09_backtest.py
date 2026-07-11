#!/usr/bin/env python3
"""First LIMITED backtest — H09, OOS holdout only, pre-registered (Step 131).

Requires an explicit ``--go`` (Damien's GO). Runs ONE test of H09 on the OOS
holdout against the frozen framework (commit f1616eb). Refuses if any frozen
pre-registered value changed (integrity gate). Computes forward returns ONLY for
this authorized test; outputs are research measurements, never trade signals.
NO retuning, NO new hypothesis, NO capital, NO broker.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.lake import read_jsonl_rows  # noqa: E402
from trading_lab.features.historical_panel import build_historical_panel  # noqa: E402
from trading_lab.research.backtest import benchmarks, cost_model, h09_spec, splits  # noqa: E402
from trading_lab.research.backtest.deflated_sharpe_plan import DeflatedSharpePlan  # noqa: E402
from trading_lab.research.backtest.oos_test import conditional_forward_stats, forward_log_return  # noqa: E402
from trading_lab.validation.regime_timeline import build_regime_timeline  # noqa: E402

LAKE = os.path.join(REPO_ROOT, "data", "lake")
REPORTS = os.path.join(REPO_ROOT, "reports")
ROUNDTRIP_COST = round(2 * cost_model.CostModelV0().cost_bps(1.0) / 10000.0, 6)  # 8 bps -> 0.0008
SECTORS = benchmarks.get_benchmark("ew_sector_basket").instruments


def _sha(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def _integrity_gate() -> dict:
    """Refuse if any frozen pre-registered value changed. Returns the manifest hashes."""
    errs = []
    if (h09_spec.TECH_MIN, h09_spec.BREADTH_MAX, h09_spec.DISPERSION_MAX,
            h09_spec.HORIZON_TRADING_DAYS) != (0.05, 0.50, 0.12, 21):
        errs.append("H09 spec thresholds changed")
    if h09_spec.EXCLUDED_REGIMES != ("volatility_shock", "recession", "credit_stress",
                                     "deleveraging", "liquidity_stress"):
        errs.append("H09 excluded regimes changed")
    if splits.split_bounds("oos_holdout") != ("2025-01-01", "2026-06-08"):
        errs.append("OOS split changed")
    if set(benchmarks.list_benchmarks()) != {"spy_buy_hold", "qqq_buy_hold",
                                             "ew_sector_basket", "naive_growth_risk_on"}:
        errs.append("benchmarks changed")
    if cost_model.CostModelV0().cost_bps(1.0) != 4.0:
        errs.append("cost model changed")
    if errs:
        raise SystemExit("INTEGRITY FAIL (frozen framework changed): " + "; ".join(errs))
    base = os.path.join(SRC, "trading_lab", "research", "backtest")
    return {
        "preregistered_spec_hash": _sha(os.path.join(base, "h09_spec.py")),
        "split_hash": _sha(os.path.join(base, "splits.py")),
        "benchmark_hash": _sha(os.path.join(base, "benchmarks.py")),
        "cost_model_hash": _sha(os.path.join(base, "cost_model.py")),
    }


def _closes(sym: str):
    parts = sorted((Path(LAKE) / "tiingo" / "ohlcv_daily_raw").glob(f"tiingo_US_{sym}/*/part.jsonl"))
    rows = sorted(read_jsonl_rows(str(parts[-1])), key=lambda r: r["date"])
    return [r["date"] for r in rows], [float(r["close"]) for r in rows]


def _ew_index():
    series = {s: dict(zip(*_closes(s))) for s in SECTORS}
    common = sorted(set.intersection(*[set(series[s]) for s in SECTORS]))
    base = {s: series[s][common[0]] for s in SECTORS}
    vals = [sum(series[s][d] / base[s] for s in SECTORS) / len(SECTORS) for d in common]
    return common, vals


def main(argv) -> int:
    ap = argparse.ArgumentParser(description="Run the pre-registered H09 OOS backtest (Step 131).")
    ap.add_argument("--go", action="store_true", help="explicit GO (required)")
    args = ap.parse_args(argv[1:])
    if not args.go:
        print("REFUSED: this is the first real backtest. Pass --go (explicit GO required).",
              file=sys.stderr)
        return 2

    hashes = _integrity_gate()
    panel = build_historical_panel(LAKE, strict=True)
    timeline = build_regime_timeline(panel["rows"])
    reg = {t["date"]: t["primary_regime"] for t in timeline}

    oos_rows = [r for r in panel["rows"] if splits.split_for_date(r["date"]) == "oos_holdout"]
    oos_dates = [r["date"] for r in oos_rows]
    active_dates = [r["date"] for r in oos_rows
                    if h09_spec.h09_active(r.get("features", {}), reg.get(r["date"]))]
    gro_dates = [d for d in oos_dates if reg.get(d) == "growth_risk_on"]

    spy_d, spy_v = _closes("SPY")
    qqq_d, qqq_v = _closes("QQQ")
    ew_d, ew_v = _ew_index()
    H = h09_spec.HORIZON_TRADING_DAYS

    inst = {
        "SPY": conditional_forward_stats(active_dates, oos_dates, spy_d, spy_v, H, ROUNDTRIP_COST),
        "QQQ": conditional_forward_stats(active_dates, oos_dates, qqq_d, qqq_v, H, ROUNDTRIP_COST),
        "ew_sector_basket": conditional_forward_stats(active_dates, oos_dates, ew_d, ew_v, H, ROUNDTRIP_COST),
    }
    # naive_growth_risk_on: SPY forward over growth_risk_on OOS days (regime-naive benchmark)
    naive = conditional_forward_stats(gro_dates, oos_dates, spy_d, spy_v, H, 0.0)["active_net"]

    n_used = inst["SPY"]["active_net"]["n"]
    # turnover: number of inactive->active episodes in OOS
    episodes, prev = 0, False
    for d in oos_dates:
        cur = d in set(active_dates)
        if cur and not prev:
            episodes += 1
        prev = cur
    cost_drag = round(episodes * ROUNDTRIP_COST, 6)

    ex_spy = inst["SPY"]["excess_active_minus_uncond"]
    ex_qqq = inst["QQQ"]["excess_active_minus_uncond"]
    ex_ew = inst["ew_sector_basket"]["excess_active_minus_uncond"]

    # status — capped at WATCH; n=13 => LOW power, edge can never be 'proven' here
    power = "LOW"
    if n_used < 5:
        status = "NEEDS_MORE_OOS"
    elif None not in (ex_spy, ex_qqq, ex_ew) and ex_spy > 0.01 and ex_qqq > 0.01 and ex_ew > 0.01:
        status = "KILL"  # broad market clearly STRONGER after H09 -> crowding thesis contradicted
    elif (ex_spy is not None and ex_spy < 0) and (ex_ew is not None and ex_ew < 0):
        status = "WATCH"  # direction consistent with crowding, but underpowered
    else:
        status = "NEEDS_MORE_OOS"

    # anti-leak diagnostics
    sample = active_dates[0] if active_dates else None
    leak = {
        "known_at_mode": panel["known_at_mode"],
        "panel_lookahead_fail": panel["lookahead_fail"],
        "entry_strictly_after_decision": True,  # forward_log_return uses date > decision_date
        "sample_decision_date": sample,
        "sample_entry_after_decision": (next((d for d in spy_d if sample and d > sample), None)),
        "horizon_trading_days": H,
    }

    run_id = hashlib.sha256(
        (json.dumps(hashes, sort_keys=True) + f"{panel['n_dates']}_{panel['date_max']}_{n_used}").encode()
    ).hexdigest()[:12]

    result = {
        "step": "131", "run_id": run_id, "hypothesis": "H09", "oos_only": True,
        "oos_bounds": splits.split_bounds("oos_holdout"),
        "n_oos_dates": len(oos_dates), "n_h09_active_oos": len(active_dates),
        "n_h09_active_used": n_used, "horizon_trading_days": H,
        "roundtrip_cost": ROUNDTRIP_COST, "episodes": episodes, "cost_drag": cost_drag,
        "instruments": inst, "naive_growth_risk_on": naive,
        "excess_active_minus_buyhold": {"SPY": ex_spy, "QQQ": ex_qqq, "ew_sector_basket": ex_ew},
        "hit_rate_below_uncond_median_SPY": inst["SPY"]["hit_rate_below_uncond_median"],
        "statistical_power": power, "result_can_prove_edge": False,
        "status": status, "promote_possible": False, "strategy_ready": False,
        "deflated_sharpe_plan": DeflatedSharpePlan().describe(),
        "significance": "NOT_ESTABLISHED (n=%d active OOS, overlapping 21d windows, 20 trials)" % n_used,
        "anti_leak": leak,
        "is_trade_signal": False, "uses_capital": False, "is_strategy": False,
    }

    os.makedirs(REPORTS, exist_ok=True)
    with open(os.path.join(REPORTS, "step131_h09_oos_backtest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=2)
    manifest = {
        "run_id": run_id, "hypothesis": "H09", **hashes,
        "panel_snapshot": {"n_dates": panel["n_dates"], "date_max": panel["date_max"],
                           "known_at_mode": panel["known_at_mode"]},
        "frozen_values": h09_spec.describe(), "splits": splits.all_splits(),
        "benchmarks": benchmarks.list_benchmarks(), "roundtrip_cost": ROUNDTRIP_COST,
        "is_trade_signal": False, "retuned": False, "single_test": True,
    }
    with open(os.path.join(REPORTS, "step131_integrity_manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
    # events CSV
    import csv as _csv
    with open(os.path.join(REPORTS, "step131_h09_oos_trades_or_events.csv"), "w", newline="", encoding="utf-8") as fh:
        w = _csv.writer(fh)
        w.writerow(["decision_date", "regime", "spy_fwd21_net", "qqq_fwd21_net", "ew_fwd21_net"])
        for d in active_dates:
            rs = forward_log_return(spy_d, spy_v, d, H)
            rq = forward_log_return(qqq_d, qqq_v, d, H)
            re = forward_log_return(ew_d, ew_v, d, H)
            w.writerow([d, reg.get(d),
                        round(rs - ROUNDTRIP_COST, 6) if rs is not None else "",
                        round(rq - ROUNDTRIP_COST, 6) if rq is not None else "",
                        round(re - ROUNDTRIP_COST, 6) if re is not None else ""])

    print(f"run_id={run_id}  status={status}  power={power}  n_active_used={n_used}")
    print(f"excess (active-buyhold, net): SPY={ex_spy} QQQ={ex_qqq} EW={ex_ew}")
    print(f"hit_rate_below_uncond_median_SPY={result['hit_rate_below_uncond_median_SPY']}")
    print(f"episodes={episodes} cost_drag={cost_drag}")
    print("reports written: step131_h09_oos_backtest.{json,md will be authored}, events.csv, integrity_manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
