"""Independent preflight audit (Step 128).

Checks every backtest-readiness gate from the dry-run + frozen artefacts and emits
PASS / WARN / FAIL. **No returns.** A FAIL means the first backtest (Step 131) must
NOT run.
"""
from __future__ import annotations

from typing import Dict

from . import splits
from .benchmarks import BENCHMARKS
from .deflated_sharpe_plan import DeflatedSharpePlan

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
MIN_OOS_ACTIVE_DAYS = 10  # need enough H09-active days in OOS to even consider a test


def preflight_audit(dry_run: dict) -> dict:
    checks: Dict[str, dict] = {}

    def add(name, ok, level_if_bad, detail):
        checks[name] = {"status": PASS if ok else level_if_bad, "detail": detail}

    add("pit_strict", dry_run.get("known_at_mode") == "strict_market_calendar", FAIL,
        f"known_at_mode={dry_run.get('known_at_mode')}")
    add("no_lookahead", dry_run.get("lookahead_fail") == 0, FAIL,
        f"lookahead_fail={dry_run.get('lookahead_fail')}")
    add("cost_model_present", bool(dry_run.get("cost_model")) and dry_run["cost_model"].get("optimised") is False,
        FAIL, "cost model v0 present and non-optimised")
    add("benchmarks_frozen", len(dry_run.get("benchmarks_frozen", [])) >= 3 and len(BENCHMARKS) >= 3,
        FAIL, f"{len(dry_run.get('benchmarks_frozen', []))} benchmarks")
    add("split_frozen_oos_reserved", any(n == "oos_holdout" for n, _, _ in splits.SPLITS), FAIL,
        "oos_holdout 2025-2026 reserved")
    add("h09_features_present", dry_run.get("all_h09_features_present", False), FAIL,
        str(dry_run.get("feature_availability")))
    add("returns_not_computed", dry_run.get("returns_computed") is False, FAIL,
        "dry-run computes no returns (correct)")
    oos_active = dry_run.get("per_split", {}).get("oos_holdout", {}).get("n_h09_active", 0)
    add("oos_active_sufficient", oos_active >= MIN_OOS_ACTIVE_DAYS, WARN,
        f"{oos_active} H09-active days in OOS holdout (>= {MIN_OOS_ACTIVE_DAYS} wanted)")
    add("deflated_sharpe_plan", DeflatedSharpePlan().authorized_tests_now == 1, FAIL,
        "single authorized test (H09), deflated-Sharpe plan documented")

    n_fail = sum(1 for c in checks.values() if c["status"] == FAIL)
    n_warn = sum(1 for c in checks.values() if c["status"] == WARN)
    verdict = FAIL if n_fail else (WARN if n_warn else PASS)
    return {
        "step": "128", "verdict": verdict, "n_fail": n_fail, "n_warn": n_warn,
        "checks": checks,
        "go_allowed": verdict in (PASS, WARN),  # WARN may proceed with caveat; FAIL blocks
        "is_trade_signal": False, "uses_pnl": False,
    }
