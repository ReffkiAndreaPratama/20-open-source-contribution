# Open-Source Contribution — stringkit `truncate()`

A complete, review-ready contribution to a small open-source library:
the bug hunt, the fix branch, regression tests, a changelog entry, a
`git format-patch` artefact, and a PR body — all verified automatically.

## The bug

`stringkit.truncate(text, max_len)` (vendored in `upstream/` at 0.3.0)
documents "at most `max_len` characters" but breaks the contract twice:

- the ellipsis is appended **outside** the length budget, so results are
  `max_len + 1` chars;
- the cut slices **mid-word** (`"hello world"` at 8 → `"hello wo…"`).

## The fix

`patches/0001-fix-truncate-word-boundary-and-length.patch`
(generated with `git format-patch` from branch `fix/truncate-word-boundary`):

- counts the ellipsis inside the `max_len` budget;
- backs off to the last space when the cut contains one, hard-cutting only
  single long words;
- raises `ValueError` when `max_len` can't fit the ellipsis;
- adds an optional `ellipsis` parameter (backwards compatible);
- ships regression tests and a CHANGELOG entry.

`PR_DESCRIPTION.md` is the pull-request body: summary with a before/after
table, test plan, and reviewer notes on compatibility.

## Verify it yourself

```sh
cd 20-open-source-contribution
python -m unittest discover -s tests -v
```

The suite proves the lifecycle end to end: the vendored buggy upstream
passes its own tests; the regression tests **fail** on it; after
`git apply`-ing the patch the full suite **passes**.

```
Ran 4 tests in 0.9s — OK
```

Or manually:

```sh
cp -r upstream /tmp/check && cd /tmp/check
git apply ../patches/0001-fix-truncate-word-boundary-and-length.patch
python -m unittest discover -s tests -v
```

## Layout

```
upstream/                            stringkit 0.3.0 (buggy main)
patches/0001-*.patch                 the fix as a format-patch mail patch
PR_DESCRIPTION.md                    pull-request body
UPSTREAM.md                          fork → branch → patch → PR workflow
tests/test_contribution.py           before/after patch verification
tests/fixtures/test_truncate_regression.py   regression tests (committed copy)
```

## Design notes

**Small, sharp fixes merge.** The contribution touches one function, keeps
the signature backwards-compatible, updates the changelog, and brings its
own failing-first tests — the shape maintainers accept quickly.

**Contracts over implementations.** The bug wasn't a typo; it was a violated
documented contract ("at most `max_len`"). The regression tests pin the
*contract* (length ≤ budget, word boundaries, error case) rather than the
implementation, so future refactors stay honest.

**Patches are portable artefacts.** `git format-patch` output applies with
`git apply` (or `patch -p1`) anywhere — no account, remote or PR required to
review the change. The verification test treats the patch file itself as
the deliverable under test.

## Screenshot

Not applicable — this is a patch artefact. Run the tests and read
`PR_DESCRIPTION.md` for the before/after table.
