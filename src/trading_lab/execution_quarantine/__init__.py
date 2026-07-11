"""execution_quarantine — ISOLATED package, DISABLED BY DEFAULT.

There is no broker, no order routing, no network path to any exchange in this
build. ``research`` must NEVER import this package (enforced by
``tools/check_import_boundaries.py``).

Reaching real or paper execution is a deliberate, gated, human-GO decision that
does not exist yet. See ``disabled`` and
``studies/07_architecture_decisions/adr_0004_research_execution_boundary.md``.
"""
from __future__ import annotations
