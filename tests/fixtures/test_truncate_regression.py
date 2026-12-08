"""Regression tests for the truncate() length/boundary fix.

truncate() promised "at most max_len characters" and broke the promise
twice: the ellipsis was appended *outside* the budget (result was
max_len + 1) and the cut landed mid-word. These tests pin the contract.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stringkit import truncate  # noqa: E402


class TruncateContractTests(unittest.TestCase):
    def test_result_never_exceeds_max_len(self):
        for max_len in range(2, 20):
            result = truncate("hello world this is a long sentence", max_len)
            self.assertLessEqual(len(result), max_len, f"max_len={max_len} -> {result!r}")

    def test_result_never_exceeds_with_custom_ellipsis(self):
        result = truncate("hello world this is long", 10, ellipsis="...")
        self.assertLessEqual(len(result), 10)
        self.assertTrue(result.endswith("..."))

    def test_cut_falls_on_word_boundary(self):
        self.assertEqual(truncate("hello world foo bar", 12), "hello…")
        self.assertEqual(truncate("aaaa bbbb cccc", 9), "aaaa…")

    def test_single_long_word_is_hard_cut_within_budget(self):
        result = truncate("supercalifragilistic", 8)
        self.assertEqual(result, "superca…")
        self.assertEqual(len(result), 8)

    def test_exact_fit_is_unchanged(self):
        self.assertEqual(truncate("12345678", 8), "12345678")

    def test_max_len_smaller_than_ellipsis_raises(self):
        with self.assertRaises(ValueError):
            truncate("hello", 0)
        with self.assertRaises(ValueError):
            truncate("hello", 2, ellipsis="...")


if __name__ == "__main__":
    unittest.main()
