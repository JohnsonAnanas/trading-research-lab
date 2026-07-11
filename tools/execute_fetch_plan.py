#!/usr/bin/env python3
"""Execute a Step-53 fetch plan (Step 54 CLI).

No-network by default: without BOTH ``--allow-network`` and ``--go`` the command
exits non-zero **before** any network access. With both, it executes the audited
plan (Stooq only), writes JSONL under ``--lake-root`` and a registry under
``--registry`` (both gitignored), and writes a metadata-only manifest.

Usage
-----
    python tools/execute_fetch_plan.py \
        --plan reports/step53_stooq_first_fetch_plan.json \
        --lake-root data/lake \
        --registry data/registry.sqlite \
        --manifest reports/step54_first_stooq_fetch_manifest.json \
        --allow-network --go
"""
from __future__ import annotations

import argparse
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO_ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from trading_lab.data.fetch_executor import (  # noqa: E402
    FetchExecutionError,
    execute_fetch_plan,
)
from trading_lab.data.fetch_plan import plan_from_json  # noqa: E402


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description="Execute a Step-53 fetch plan (Stooq).")
    ap.add_argument("--plan", required=True, help="path to the Step-53 plan JSON")
    ap.add_argument("--lake-root", required=True, help="lake root (gitignored)")
    ap.add_argument("--registry", required=True, help="registry sqlite path (gitignored)")
    ap.add_argument("--manifest", default="", help="manifest JSON output path")
    ap.add_argument("--allow-network", action="store_true", help="opt in to network (required)")
    ap.add_argument("--go", action="store_true", help="explicit human GO (required)")
    args = ap.parse_args(argv[1:])

    with open(args.plan, "r", encoding="utf-8") as fh:
        plan = plan_from_json(fh.read())

    try:
        result = execute_fetch_plan(
            plan, lake_root=args.lake_root, registry_path=args.registry,
            allow_network=args.allow_network, go=args.go, manifest_path=args.manifest,
        )
    except FetchExecutionError as exc:
        print(f"REFUSED (no network performed): {exc}", file=sys.stderr)
        return 2

    print(f"plan_id            : {result.plan_id}")
    print(f"provider           : {result.provider}")
    print(f"attempted          : {result.instruments_attempted}")
    print(f"succeeded          : {result.instruments_succeeded}")
    print(f"failed             : {result.instruments_failed}")
    print(f"snapshots          : {len(result.dataset_snapshots)}")
    print(f"registry           : {result.registry_path}")
    print(f"manifest           : {result.manifest_path}")
    print(f"all_succeeded      : {result.all_succeeded}")
    for err in result.errors:
        print(f"  error: {err}", file=sys.stderr)
    return 0 if result.all_succeeded else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
