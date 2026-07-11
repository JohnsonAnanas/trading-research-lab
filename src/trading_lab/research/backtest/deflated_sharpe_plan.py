"""Multiple-testing / deflated-Sharpe PLAN (Step 124).

Documents how a future H09 test will guard against multiple-testing self-deception.
**No Sharpe is computed here** — this is the plan + trial accounting only.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class DeflatedSharpePlan:
    #: Hypotheses considered in the lab so far (Step 102 generated 20).
    hypotheses_considered: int = 20
    #: Hypotheses that survived refutation to RESEARCH_READY/PIT_READY (Steps 109/119).
    survivors: int = 13
    #: Distinct backtest configurations tried so far (none — first test pending).
    backtests_run_so_far: int = 0
    #: The single test authorized now.
    authorized_tests_now: int = 1
    authorized_hypothesis: str = "H09"
    #: Rule: report DEFLATED Sharpe (López de Prado), correcting for the trial count,
    #: on the OOS holdout only; raw in-sample Sharpe is never the verdict.
    correction: str = "deflated_sharpe_ratio_lopez_de_prado"
    #: Minimum bar so we don't fool ourselves (placeholder, applied only at test time).
    min_deflated_sharpe_gt: float = 0.0
    rationale: List[str] = field(default_factory=lambda: [
        "Only H09 is authorized now: it is the single PIT_READY hypothesis chosen pre-result "
        "(Step 119); testing all survivors would be multiple-testing abuse.",
        "Trial count (hypotheses_considered) feeds the deflation: the more we looked, the higher "
        "the bar a single result must clear.",
        "Verdict is on the OOS holdout with a DEFLATED Sharpe > threshold AND beating the frozen "
        "benchmarks net of costs — not raw in-sample numbers.",
        "Sharpe is NOT computed in this pack; this is the plan only.",
    ])

    def describe(self) -> dict:
        d = dict(self.__dict__)
        d["sharpe_computed_here"] = False
        return d
