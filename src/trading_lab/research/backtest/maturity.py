"""H09 event-maturity tracking (Steps 132-133).

Groups H09-active OOS days into episodes and computes, **using the market calendar
only**, the earliest date on which each episode's 21-session forward window would be
complete. **No returns are computed** — an episode is just ``pending`` or
``measurable`` relative to the available data end. This protects the frozen test:
nothing is measured before it is mature.
"""
from __future__ import annotations

from datetime import date
from typing import Dict, List, Set

from ...data.market_calendar import next_trading_day


def group_episodes(ordered_dates: List[str], active_set: Set[str]) -> List[Dict]:
    """Maximal consecutive runs (in the ordered date sequence) of active days."""
    episodes: List[Dict] = []
    cur: List[str] = []
    for d in ordered_dates:
        if d in active_set:
            cur.append(d)
        elif cur:
            episodes.append({"start": cur[0], "end": cur[-1], "dates": list(cur), "n": len(cur)})
            cur = []
    if cur:
        episodes.append({"start": cur[0], "end": cur[-1], "dates": list(cur), "n": len(cur)})
    return episodes


def forward_complete_date(decision_date: str, horizon: int) -> str:
    """Date on which a decision's 21-session forward window completes.

    Entry = first session strictly after the decision; exit = ``horizon`` sessions later.
    Pure calendar arithmetic (no prices), so it works for future dates too.
    """
    d = next_trading_day(date.fromisoformat(decision_date))   # entry session
    for _ in range(horizon):
        d = next_trading_day(d)                               # +horizon sessions -> exit
    return d.isoformat()


def episode_maturity(episode: Dict, horizon: int, last_data_date: str) -> Dict:
    """Per-episode maturity: the episode is measurable once its LAST decision matures."""
    fwd_complete = forward_complete_date(episode["end"], horizon)
    return {
        "decision_start": episode["start"], "decision_end": episode["end"],
        "n_active_days": episode["n"],
        "earliest_forward_complete_date": fwd_complete,
        "status": "measurable" if fwd_complete <= last_data_date else "pending",
    }


def maturity_table(ordered_dates: List[str], active_set: Set[str], horizon: int,
                   last_data_date: str) -> List[Dict]:
    return [episode_maturity(ep, horizon, last_data_date)
            for ep in group_episodes(ordered_dates, active_set)]
