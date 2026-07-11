"""The import-boundary checker must PASS on src and FAIL on the bad fixture.

This is the decisive guard of Step 45E: a deliberately illegal import
(``research`` -> ``execution_quarantine``) must be caught structurally.
The checker is invoked as a subprocess via ``sys.executable`` so we exercise
the real CLI exit codes.
"""
from __future__ import annotations

import os
import subprocess
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKER = os.path.join(REPO_ROOT, "tools", "check_import_boundaries.py")
BAD_FIXTURE = os.path.join("tests", "fixtures", "import_boundary_bad")


def _run(target_root: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, CHECKER, target_root],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


class TestImportBoundaries(unittest.TestCase):
    def test_src_passes(self) -> None:
        res = _run("src")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_bad_fixture_fails(self) -> None:
        res = _run(BAD_FIXTURE)
        # Must fail on purpose.
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)
        self.assertIn("execution_quarantine", res.stderr)


if __name__ == "__main__":
    unittest.main()
