"""FIXTURE — intentionally illegal.

A ``research`` module that imports ``execution_quarantine``, which the
boundary checker MUST reject. This file is only ever read statically by
``tools/check_import_boundaries.py``; it is never imported at runtime.
"""
from __future__ import annotations

import trading_lab.execution_quarantine  # noqa: F401  -- forbidden ON PURPOSE
