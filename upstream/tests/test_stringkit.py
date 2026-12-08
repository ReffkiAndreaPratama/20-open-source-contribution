"""Tests for stringkit (as shipped upstream)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stringkit import slugify, truncate, word_count  # noqa: E402


class SlugifyTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_accents_fold(self):
        self.assertEqual(slugify("Café Über"), "cafe-uber")

    def test_word_count(self):
        self.assertEqual(word_count("one two  three"), 3)


class TruncateBasicTests(unittest.TestCase):
    def test_short_text_unchanged(self):
        self.assertEqual(truncate("hello", 10), "hello")

    def test_long_text_gets_ellipsis(self):
        self.assertTrue(truncate("hello world", 8).startswith("hello"))
        self.assertTrue(truncate("hello world", 8).endswith("…"))


if __name__ == "__main__":
    unittest.main()
