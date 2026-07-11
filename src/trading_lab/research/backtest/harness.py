"""Backtest harness — DRY-RUN ONLY (Step 127).

Loads the panel, cost model, benchmarks, split and H09 spec, and validates the
scaffold: counts dates per split, counts H09-active days, checks feature
availability and no-lookahead. It **computes no returns / PnL / Sharpe** — there is
deliberately no return-computation method. The real backtest is Step 131 (GO-gated).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from . import h09_spec, splits
from .benchmarks import list_benchmarks
from .cost_model import CostModelV0


@dataclass
class BacktestHarness:
    panel_summary: dict
    panel_rows: List[dict]
    timeline: List[dict]          # [{date, primary_regime}, ...]
    cost_model: CostModelV0

    def _regime_by_date(self) -> Dict[str, str]:
        return {t["date"]: t["primary_regime"] for t in self.timeline}

    def dry_run(self) -> dict:
        """Validate the scaffold. NO returns are computed (by construction)."""
        reg = self._regime_by_date()
        per_split = {name: {"n_dates": 0, "n_h09_active": 0} for name, _, _ in splits.SPLITS}
        n_active_total = 0
        for r in self.panel_rows:
            d = r["date"]
            sp = splits.split_for_date(d)
            if sp is None:
                continue
            per_split[sp]["n_dates"] += 1
            if h09_spec.h09_active(r.get("features", {}), reg.get(d)):
                per_split[sp]["n_h09_active"] += 1
                n_active_total += 1

        present = set().union(*[set(r.get("features", {})) for r in self.panel_rows]) if self.panel_rows else set()
        feature_availability = {f: (f in present) for f in h09_spec.REQUIRED_FEATURES}
        n_dates = len(self.panel_rows)
        return {
            "step": "127", "dry_run": True, "returns_computed": False,
            "known_at_mode": self.panel_summary.get("known_at_mode"),
            "lookahead_fail": self.panel_summary.get("lookahead_fail"),
            "n_dates": n_dates,
            "per_split": per_split,
            "n_h09_active_total": n_active_total,
            "h09_active_pct": round(100.0 * n_active_total / n_dates, 2) if n_dates else 0.0,
            "feature_availability": feature_availability,
            "all_h09_features_present": all(feature_availability.values()),
            "benchmarks_frozen": list_benchmarks(),
            "cost_model": self.cost_model.describe(),
            "is_trade_signal": False, "uses_pnl": False,
        }
