#!/usr/bin/env python3
"""Dry-run CLI for the offline OHLCV ingestion MVP (no network, no fetch).

Reads a local Stooq-style fixture CSV and prints the ingestion *plan*
(counts, content hash, snapshot id) as JSON. It does NOT write any lake file or
registry by default. There is intentionally no ``--fetch`` here.

Usage:
    python tools/ingest_ohlcv_mvp.py tests/fixtures/stooq/spy_sample.csv --ticker SPY
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import sys

# Make src/ importable when run from the repo root.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SRC = os.path.join(_REPO_ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from trading_lab.data.ingestion.ohlcv import ingest_ohlcv_fixture_to_lake  # noqa: E402


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Offline OHLCV ingestion (dry-run only).")
    parser.add_argument("csv_path", help="local Stooq-style fixture CSV")
    parser.add_argument("--ticker", required=True)
    parser.add_argument("--dataset-name", default="ohlcv_daily_raw")
    parser.add_argument("--provider", default="stooq")
    args = parser.parse_args(argv[1:])

    # Dry-run only: lake_root/registry_path are placeholders and never written.
    result = ingest_ohlcv_fixture_to_lake(
        csv_path=args.csv_path,
        ticker=args.ticker,
        lake_root="<dry-run-no-write>",
        registry_path="<dry-run-no-write>",
        dataset_name=args.dataset_name,
        provider=args.provider,
        dry_run=True,
    )
    print(json.dumps(dataclasses.asdict(result), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
