# fix(truncate): respect max_len incl. ellipsis and cut on word boundaries

## Summary

`truncate(text, max_len)` documents that the result is "at most `max_len`
characters", but the implementation violated that contract twice:

1. **Off-by-one overflow** — the ellipsis was appended *after* slicing, so
   results were `max_len + 1` characters long, not `max_len`.
2. **Mid-word cuts** — `truncate("hello world", 8)` returned `"hello wo…"`,
   slicing through a word.

This PR counts the ellipsis inside the length budget, backs off to the last
space in the cut text when one exists (hard-cutting only single long words),
and raises `ValueError` when `max_len` is smaller than the ellipsis itself.
The ellipsis becomes configurable via a new keyword parameter
(`ellipsis="…"`, backwards compatible).

## Before / after

| Call | Before | After |
| --- | --- | --- |
| `truncate("hello world foo bar", 12)` | `"hello world f…"` (13 chars) | `"hello…"` |
| `truncate("hello world", 8)` | `"hello wo…"` (9 chars) | `"hello…"` |
| `truncate("supercalifragilistic", 8)` | `"superca…"` (9 chars, by luck) | `"superca…"` (8 chars) |
| `truncate("hello", 0)` | `"…"` | `ValueError` |

## Test plan

- [x] New regression tests in `tests/test_truncate_regression.py` covering:
  result length ≤ `max_len` for every budget 2–19, custom ellipsis length,
  word-boundary cuts, hard-cut of a single long word, exact-fit passthrough,
  and the `ValueError` cases.
- [x] Regression tests **fail on the current main** (length overflow +
  mid-word cuts) and pass with this patch.
- [x] Existing suite (`tests/test_stringkit.py`) still passes unchanged.

## Notes for reviewers

- Behaviour change is intentional but safe: callers relying on the old
  `max_len + 1` length were relying on a bug against the documented contract.
- The `ellipsis` parameter is keyword-friendly and defaulted, so existing
  positional callers are unaffected.
- CHANGELOG updated under [Unreleased] → Fixed.
