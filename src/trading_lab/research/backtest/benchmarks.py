"""Benchmark definitions (Step 122).

The set of benchmarks a future H09 test MUST beat to be interesting. Frozen
**before** any result (choosing a benchmark after seeing results is forbidden).
Definitions/rationale only — **no returns computed here.**
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Benchmark:
    name: str
    instruments: Tuple[str, ...]
    rationale: str


#: Frozen benchmark registry (decided pre-result, Step 122).
BENCHMARKS: Dict[str, Benchmark] = {
    "spy_buy_hold": Benchmark(
        "spy_buy_hold", ("SPY",),
        "passive equity-beta baseline: any edge must beat just holding the index."),
    "qqq_buy_hold": Benchmark(
        "qqq_buy_hold", ("QQQ",),
        "growth/tech-beta baseline: H09 is ABOUT tech leadership, so it must beat tech beta, "
        "not merely ride it."),
    "ew_sector_basket": Benchmark(
        "ew_sector_basket",
        ("XLK", "XLY", "XLC", "XLF", "XLI", "XLE", "XLP", "XLU", "XLV", "XLRE", "XLB"),
        "broad-breadth baseline: H09 claims narrow != broad, so an equal-weight broad basket is "
        "the natural 'breadth' control."),
    "naive_growth_risk_on": Benchmark(
        "naive_growth_risk_on", ("SPY",),
        "regime-naive baseline: hold equity only while growth_risk_on is active — tests whether "
        "H09's crowding caveat adds anything beyond the plain regime label."),
}


def list_benchmarks() -> List[str]:
    return list(BENCHMARKS)


def get_benchmark(name: str) -> Benchmark:
    try:
        return BENCHMARKS[name]
    except KeyError:
        raise KeyError(f"unknown benchmark: {name!r}")
