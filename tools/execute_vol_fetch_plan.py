#!/usr/bin/env python3
"""Execute the volatility fetch (CBOE VIX/VIX3M; FRED VIXCLS fallback) — Step 67 CLI.

No-network by default: without BOTH ``--allow-network`` and ``--go`` it exits
non-zero before any network. CBOE is tried first (public CSV, no anti-bot
workaround); on CBOE failure, VIX may fall back to keyless FRED VIXCLS (level
only) unless ``--no-fred-fallback``. VIX3M is never fabricated. No key, no secret.

Usage
-----
    python tools/execute_vol_fetch_plan.py \
        --plan reports/step63_macro_fetch_plan.json \
        --lake-root data/lake --registry data/registry.sqlite \
        --manifest reports/step67_vol_fetch_manifest.json \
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

from trading_lab.data.macro_fetch_plan import plan_from_json  # noqa: E402
from trading_lab.data.vol_fetch_executor import VolExecError, execute_vol_fetch_plan  # noqa: E402


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description="Execute the volatility fetch (Step 67).")
    ap.add_argument("--plan", required=True, help="Step-63 macro plan (CBOE requests are used)")
    ap.add_argument("--lake-root", required=True)
    ap.add_argument("--registry", required=True)
    ap.add_argument("--manifest", default="")
    ap.add_argument("--allow-network", action="store_true")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--no-fred-fallback", action="store_true")
    args = ap.parse_args(argv[1:])

    with open(args.plan, "r", encoding="utf-8") as fh:
        plan = plan_from_json(fh.read())
    cboe_requests = [r for r in plan.requests if r.provider == "cboe"]

    try:
        result = execute_vol_fetch_plan(
            cboe_requests, lake_root=args.lake_root, registry_path=args.registry,
            manifest_path=args.manifest, allow_network=args.allow_network, go=args.go,
            allow_fred_fallback=not args.no_fred_fallback,
        )
    except VolExecError as exc:
        print(f"REFUSED (no network performed): {exc}", file=sys.stderr)
        return 2

    print(f"attempted          : {result.requests_attempted}")
    print(f"succeeded          : {result.requests_succeeded}")
    print(f"failed             : {result.requests_failed}")
    print(f"fred fallback used : {result.fallback_used}")
    print(f"term_structure     : {'READY' if result.term_structure_ready else 'UNAVAILABLE'}")
    print(f"manifest           : {result.manifest_path}")
    for w in result.warnings:
        print(f"  warn: {w}")
    for e in result.errors:
        print(f"  error: {e}", file=sys.stderr)
    return 0 if result.requests_succeeded else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
