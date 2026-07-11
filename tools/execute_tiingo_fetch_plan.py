#!/usr/bin/env python3
"""Execute a Step-56 Tiingo fetch plan (Step 57 CLI).

No-network by default: without BOTH ``--allow-network`` and ``--go`` (and a token
in ``TIINGO_API_TOKEN``) the command exits non-zero **before** any network access.
The token is read from the environment by the executor and is **never printed**.

Usage
-----
    TIINGO_API_TOKEN=... python tools/execute_tiingo_fetch_plan.py \
        --plan reports/step56_tiingo_first_fetch_plan.json \
        --lake-root data/lake \
        --registry data/registry.sqlite \
        --manifest reports/step57_first_tiingo_fetch_manifest.json \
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

from trading_lab.data.fetch_plan import plan_from_json  # noqa: E402
from trading_lab.data.providers.tiingo_fetcher import TiingoTokenMissingError  # noqa: E402
from trading_lab.data.tiingo_fetch_executor import (  # noqa: E402
    TiingoFetchError,
    execute_tiingo_fetch_plan,
)


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description="Execute a Step-56 Tiingo fetch plan.")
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
        result = execute_tiingo_fetch_plan(
            plan, lake_root=args.lake_root, registry_path=args.registry,
            manifest_path=args.manifest, allow_network=args.allow_network, go=args.go,
        )
    except (TiingoFetchError, TiingoTokenMissingError) as exc:
        # Never prints a token (executor/fetcher sanitize before raising).
        print(f"REFUSED (no network performed): {exc}", file=sys.stderr)
        return 2

    print(f"plan_id        : {result.plan_id}")
    print(f"provider       : {result.provider}")
    print(f"attempted      : {result.instruments_attempted}")
    print(f"succeeded      : {result.instruments_succeeded}")
    print(f"failed         : {result.instruments_failed}")
    print(f"snapshots      : {len(result.dataset_snapshots)}")
    print(f"registry       : {result.registry_path}")
    print(f"manifest       : {result.manifest_path}")
    print(f"all_succeeded  : {result.all_succeeded}")
    print(f"token_logged   : {result.token_was_logged}")  # always False
    for err in result.errors:
        print(f"  error: {err}", file=sys.stderr)
    return 0 if result.all_succeeded else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
