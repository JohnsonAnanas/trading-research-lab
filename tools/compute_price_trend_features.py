#!/usr/bin/env python3
"""Compute first real price-trend features for SPY/QQQ (Step 59 CLI).

Read-only over the local lake. **No network, no token, no strategy, no signal,
no regime classification.** Writes a JSONL feature artefact under the gitignored
``--output`` path and a committable latest/aggregate JSON under ``--latest``.

Usage
-----
    python tools/compute_price_trend_features.py \
        --manifest reports/step57_first_tiingo_fetch_manifest.json \
        --audit reports/step58_data_quality_audit.json \
        --output data/lake/features/price_trend/step59_price_trend_features.jsonl \
        --latest reports/step59_price_trend_feature_latest.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.features.price_trend import compute_spy_qqq_price_trend_features  # noqa: E402


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description="Compute SPY/QQQ price-trend features (read-only).")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--audit", required=True)
    ap.add_argument("--output", default="", help="gitignored JSONL feature artefact path")
    ap.add_argument("--latest", default="", help="committable latest/aggregate JSON path")
    ap.add_argument("--asof", default=None, help="override decision asof date (default: fetch date)")
    args = ap.parse_args(argv[1:])

    summary = compute_spy_qqq_price_trend_features(
        args.manifest, args.audit, asof_date=args.asof,
        output_path=(args.output or None),
    )
    if args.latest:
        with open(args.latest, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2)
            fh.write("\n")

    print(f"asof_date      : {summary['asof_date']}")
    print(f"symbols        : {summary['symbols']}")
    print(f"is_trade_signal: {summary['is_trade_signal']}")
    print(f"artefact       : {summary['feature_artifact_path']}")
    for sym in summary["symbols"]:
        latest = summary["latest"][sym]
        print(f"  {sym}: return_63d={latest['return_63d']} "
              f"above_sma200={latest['price_above_sma200']} "
              f"close={latest['latest_close']} sma200={latest['sma200']} "
              f"ref_bar={latest['reference_bar_date']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
