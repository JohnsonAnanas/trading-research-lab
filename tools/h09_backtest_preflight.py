#!/usr/bin/env python3
"""H09 backtest PREFLIGHT (Steps 127-129) — dry-run only, NEVER a backtest.

Builds the strict-PIT panel + regime timeline, runs the harness dry-run and the
preflight audit, and prints GO/NO-GO readiness. It computes **no returns / PnL /
Sharpe**. The actual first limited backtest is **Step 131** and requires an
explicit human GO — it is intentionally NOT implemented here.

Usage:
    python tools/h09_backtest_preflight.py
"""
from __future__ import annotations

import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.historical_panel import build_historical_panel  # noqa: E402
from trading_lab.research.backtest.cost_model import CostModelV0  # noqa: E402
from trading_lab.research.backtest.harness import BacktestHarness  # noqa: E402
from trading_lab.research.backtest.preflight import preflight_audit  # noqa: E402
from trading_lab.validation.regime_timeline import build_regime_timeline  # noqa: E402


def main(argv: list) -> int:
    panel = build_historical_panel("data/lake", strict=True)
    timeline = build_regime_timeline(panel["rows"])
    harness = BacktestHarness(
        panel_summary=panel, panel_rows=panel["rows"], timeline=timeline,
        cost_model=CostModelV0(),
    )
    dry = harness.dry_run()
    pf = preflight_audit(dry)

    print(f"known_at_mode      : {dry['known_at_mode']}")
    print(f"H09-active days    : {dry['n_h09_active_total']} ({dry['h09_active_pct']}%)")
    print("per split          :")
    for sp, v in dry["per_split"].items():
        print(f"   {sp:14s} dates={v['n_dates']:5d}  h09_active={v['n_h09_active']}")
    print(f"preflight verdict  : {pf['verdict']}  (go_allowed={pf['go_allowed']})")
    for name, c in pf["checks"].items():
        print(f"   [{c['status']:4s}] {name}: {c['detail']}")
    print("\nNOTE: this is a DRY-RUN. No returns computed. The first limited backtest is "
          "Step 131 and requires an explicit GO.")

    out = os.path.join(REPO_ROOT, "reports", "step127_128_preflight.json")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"dry_run": dry, "preflight": pf}, fh, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
