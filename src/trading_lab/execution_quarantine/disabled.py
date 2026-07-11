"""Execution is disabled by default in this build.

No broker is implemented, no order is ever routed, and there is no network path
to any exchange. Enabling execution (even paper) is a future, explicitly-gated,
human-GO decision (cf ADR-0004). This module exists so the rest of the system
can *assert* that execution is off.
"""
from __future__ import annotations

#: Hard switch. Stays ``False`` for the entire research build.
EXECUTION_ENABLED: bool = False

#: Human-readable status surfaced by tests and reports.
EXECUTION_STATUS: str = "DISABLED"


def is_execution_enabled() -> bool:
    """Return whether execution is enabled. Always ``False`` in this build."""
    return EXECUTION_ENABLED


def assert_execution_disabled() -> None:
    """Raise if anything ever flips execution on without a deliberate change.

    A tripwire: research/portfolio code must never be able to reach a live or
    paper order path. If this raises, an architectural boundary was crossed.
    """
    if EXECUTION_ENABLED:
        raise RuntimeError(
            "Execution must remain DISABLED in the research build "
            "(see ADR-0004; no broker exists)."
        )
