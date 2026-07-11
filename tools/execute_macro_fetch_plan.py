#!/usr/bin/env python3
"""Execute a Step-63 macro fetch plan (Step 64 CLI).

No-network by default: without BOTH ``--allow-network`` and ``--go`` the command
exits non-zero **before** any network. FRED latest is keyless; ALFRED vintages
need ``FRED_API_KEY`` (else reported missing — never downgraded to FRED). CBOE is
skipped. No secret is printed.

Usage
-----
    python tools/execute_macro_fetch_plan.py \
        --plan reports/step63_macro_fetch_plan.json \
        --lake-root data/lake --registry data/registry.sqlite \
        --manifest reports/step64_macro_fetch_manifest.json \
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

from trading_lab.data.macro_fetch_executor import MacroExecError, execute_macro_fetch_plan  # noqa: E402
from trading_lab.data.macro_fetch_plan import plan_from_json  # noqa: E402


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description="Execute a Step-63 macro fetch plan.")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--lake-root", required=True)
    ap.add_argument("--registry", required=True)
    ap.add_argument("--manifest", default="")
    ap.add_argument("--allow-network", action="store_true")
    ap.add_argument("--go", action="store_true")
    args = ap.parse_args(argv[1:])

    with open(args.plan, "r", encoding="utf-8") as fh:
        plan = plan_from_json(fh.read())

    try:
        result = execute_macro_fetch_plan(
            plan, lake_root=args.lake_root, registry_path=args.registry,
            manifest_path=args.manifest, allow_network=args.allow_network, go=args.go,
        )
    except MacroExecError as exc:
        print(f"REFUSED (no network performed): {exc}", file=sys.stderr)
        return 2

    print(f"plan_id        : {result.plan_id}")
    print(f"attempted      : {result.requests_attempted}")
    print(f"succeeded      : {result.requests_succeeded}")
    print(f"failed         : {result.requests_failed}")
    print(f"skipped (CBOE) : {result.requests_skipped}")
    print(f"snapshots      : {len(result.series)}")
    print(f"registry       : {result.registry_path}")
    print(f"manifest       : {result.manifest_path}")
    print(f"all_succeeded  : {result.all_succeeded}")
    for err in result.errors:
        print(f"  error: {err}", file=sys.stderr)
    return 0 if result.all_succeeded else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
