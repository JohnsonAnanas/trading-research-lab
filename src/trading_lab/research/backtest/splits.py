"""Train / validation / OOS split (Step 123).

A FIXED temporal split, frozen before any result (changing it after results is
forbidden). The recent window (2025-2026) is reserved as the untouched OOS
holdout. No returns here — only date-range bookkeeping.
"""
from __future__ import annotations

from typing import List, Optional, Tuple

#: (name, start_inclusive, end_inclusive). Contiguous, non-overlapping, frozen.
SPLITS: Tuple[Tuple[str, str, str], ...] = (
    ("train_design", "2020-01-02", "2023-06-30"),
    ("validation", "2023-07-01", "2024-12-31"),
    ("oos_holdout", "2025-01-01", "2026-06-08"),
)


def all_splits() -> List[Tuple[str, str, str]]:
    return list(SPLITS)


def split_for_date(date_str: str) -> Optional[str]:
    for name, a, b in SPLITS:
        if a <= date_str <= b:
            return name
    return None


def split_bounds(name: str) -> Tuple[str, str]:
    for n, a, b in SPLITS:
        if n == name:
            return a, b
    raise KeyError(f"unknown split: {name!r}")


def is_oos(date_str: str) -> bool:
    return split_for_date(date_str) == "oos_holdout"
