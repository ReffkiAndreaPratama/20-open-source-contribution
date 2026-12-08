"""Verification tests for the stringkit truncate() contribution.

Proves the full patch lifecycle against a pristine copy of upstream:
regression tests fail on the buggy release, pass after `git apply`, and the
pre-existing suite keeps passing throughout.
Run: python -m unittest discover -s tests -v
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "upstream"
PATCH = ROOT / "patches" / "0001-fix-truncate-word-boundary-and-length.patch"


def run_suite(workdir: Path):
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=workdir, capture_output=True, text=True, timeout=120,
    )


def regression_source() -> str:
    """Regression tests from the fix branch, or the committed fixture copy."""
    proc = subprocess.run(
        ["git", "-C", str(UPSTREAM), "show", "fix/truncate-word-boundary:tests/test_truncate_regression.py"],
        capture_output=True, text=True, timeout=30,
    )
    if proc.returncode == 0:
        return proc.stdout
    fixture = ROOT / "tests" / "fixtures" / "test_truncate_regression.py"
    return fixture.read_text(encoding="utf-8")


class ContributionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.work = Path(self.tmp.name) / "upstream"
        shutil.copytree(
            UPSTREAM, self.work,
            ignore=shutil.ignore_patterns(".git", "__pycache__"),
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_upstream_at_buggy_main(self):
        # The vendored checkout is the buggy 0.3.0 release.
        result = run_suite(self.work)
        self.assertEqual(result.returncode, 0, result.stderr)
        init = (self.work / "stringkit" / "__init__.py").read_text(encoding="utf-8")
        self.assertIn("return text[:max_len] +", init)

    def test_regression_tests_fail_before_the_fix(self):
        regression = regression_source()
        (self.work / "tests" / "test_truncate_regression.py").write_text(regression, encoding="utf-8")
        result = run_suite(self.work)
        self.assertNotEqual(result.returncode, 0, "regression tests must fail on the buggy release")
        self.assertIn("FAIL:", result.stderr)

    def test_patch_applies_and_everything_passes(self):
        self.assertTrue(PATCH.exists(), f"missing patch: {PATCH}")
        patch_text = PATCH.read_text(encoding="utf-8")
        self.assertIn("fix(truncate)", patch_text)
        self.assertIn("test_truncate_regression", patch_text)

        proc = subprocess.run(["git", "apply", str(PATCH)], cwd=self.work,
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)

        result = run_suite(self.work)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK", result.stderr)

    def test_pr_description_covers_the_contract(self):
        text = (ROOT / "PR_DESCRIPTION.md").read_text(encoding="utf-8")
        for needle in ["max_len", "word boundaries", "Test plan", "ValueError"]:
            self.assertIn(needle, text)
        upstream_doc = (ROOT / "UPSTREAM.md").read_text(encoding="utf-8")
        self.assertIn("stringkit", upstream_doc)


if __name__ == "__main__":
    unittest.main()
