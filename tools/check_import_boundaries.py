#!/usr/bin/env python3
"""Import boundary checker for ``trading_lab`` (Step 45E).

Statically parses ``<ROOT>/trading_lab/**/*.py`` with the stdlib ``ast`` module
and FAILS (exit code 1) if a sub-package imports something it must not. This
turns the research/execution boundary from ADR-0004 into a structural,
machine-checked guarantee — not a promise in a document.

No project code is imported or executed: this is pure static analysis, so it is
safe to run with no dependencies installed and no network.

Usage
-----
    python tools/check_import_boundaries.py [ROOT]

``ROOT`` defaults to ``src``. The checker looks for ``<ROOT>/trading_lab`` and
scans it. Examples::

    python tools/check_import_boundaries.py src
    python tools/check_import_boundaries.py tests/fixtures/import_boundary_bad
"""
from __future__ import annotations

import ast
import os
import sys
from typing import Iterable

PACKAGE = "trading_lab"

_EXEC = "execution_quarantine"
# research may not touch execution OR any broker-ish module.
_BROKER_TOKENS = (_EXEC, "alpaca", "broker", "order_manager", "paper_track")

# Forbidden import tokens per source sub-package.
FORBIDDEN: dict[str, tuple[str, ...]] = {
    "research": _BROKER_TOKENS,
    "features": (_EXEC,),
    "data": (_EXEC,),
    "validation": (_EXEC,),
    "portfolio": (_EXEC,),
}


def _iter_py_files(pkg_root: str) -> Iterable[str]:
    for dirpath, _dirs, files in os.walk(pkg_root):
        for name in files:
            if name.endswith(".py"):
                yield os.path.join(dirpath, name)


def _subpackage(path: str, pkg_root: str) -> str:
    rel = os.path.relpath(path, pkg_root).replace("\\", "/").split("/")
    return rel[0] if len(rel) > 1 else ""


def _module_parts(path: str, pkg_root: str) -> list[str]:
    rel = os.path.relpath(path, pkg_root).replace("\\", "/").split("/")
    if rel[-1] == "__init__.py":
        rel = rel[:-1]
    else:
        rel[-1] = rel[-1][:-3]  # strip ".py"
    return [PACKAGE] + rel


def _resolve_relative(module_parts: list[str], level: int, name: str | None) -> str:
    # __package__ of the module is everything but the trailing module name.
    pkg = module_parts[:-1]
    if level > 1:
        pkg = pkg[: len(pkg) - (level - 1)]
    target = list(pkg) + ([name] if name else [])
    return ".".join(target)


def _import_targets(tree: ast.AST, module_parts: list[str]) -> list[str]:
    targets: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            targets.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                targets.append(_resolve_relative(module_parts, node.level, node.module))
            elif node.module:
                targets.append(node.module)
    return targets


def _hits(target: str, forbidden: tuple[str, ...]) -> list[str]:
    comps = target.split(".")
    return [tok for tok in forbidden if any(c == tok or c.startswith(tok) for c in comps)]


def check(root: str) -> list[str]:
    pkg_root = os.path.join(root, PACKAGE)
    if not os.path.isdir(pkg_root):
        return [f"missing package dir: {pkg_root}"]
    problems: list[str] = []
    for path in sorted(_iter_py_files(pkg_root)):
        sub = _subpackage(path, pkg_root)
        forbidden = FORBIDDEN.get(sub)
        if not forbidden:
            continue
        try:
            with open(path, "r", encoding="utf-8") as fh:
                tree = ast.parse(fh.read(), filename=path)
        except (OSError, SyntaxError) as exc:
            problems.append(f"{path}: parse error: {exc}")
            continue
        module_parts = _module_parts(path, pkg_root)
        for target in _import_targets(tree, module_parts):
            for tok in _hits(target, forbidden):
                problems.append(
                    f"{path}: '{sub}' must not import '{target}' (forbidden: {tok})"
                )
    return problems


def main(argv: list[str]) -> int:
    root = argv[1] if len(argv) > 1 else "src"
    problems = check(root)
    pkg_root = os.path.join(root, PACKAGE)
    if problems:
        print(f"IMPORT BOUNDARY VIOLATIONS ({len(problems)}) under {pkg_root}:",
              file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    print(f"OK: no import boundary violations under {pkg_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
