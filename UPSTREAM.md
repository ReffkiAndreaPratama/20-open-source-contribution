# Upstream & Contribution Workflow

## The upstream project

`upstream/` vendors **stringkit 0.3.0** — a tiny stdlib-only string-helper
library (`slugify`, `word_count`, `truncate`) with its own test suite and
changelog, checked out at the buggy release commit.

The bug: `truncate(text, max_len)` promises "at most `max_len` characters"
but appends the ellipsis *outside* the budget (results are `max_len + 1`
long) and slices mid-word (`"hello world"` at 8 → `"hello wo…"`).

## How the contribution was made

The standard fork → branch → patch → PR flow, executed locally against the
vendored clone:

```sh
# 1. Work on a topic branch off the upstream release
cd upstream
git checkout -b fix/truncate-word-boundary

# 2. Fix + regression tests + changelog, commit conventional-style
git add -A
git commit -m "fix(truncate): respect max_len incl. ellipsis and cut on word boundaries"

# 3. Export the patch exactly as it would ride a pull request
git format-patch -1 --stdout > ../patches/0001-fix-truncate-word-boundary-and-length.patch
```

With a GitHub remote the same flow continues:

```sh
git remote add fork git@github.com:<you>/stringkit.git
git push fork fix/truncate-word-boundary
gh pr create --title "fix(truncate): respect max_len incl. ellipsis and cut on word boundaries" \
             --body-file ../PR_DESCRIPTION.md
```

`PR_DESCRIPTION.md` (repo root) is the exact PR body: summary with
before/after table, test plan mapping to the regression tests, and reviewer
notes on backwards compatibility.

## Verifying the patch

`tests/test_contribution.py` proves the whole lifecycle automatically:

1. Copies upstream at the buggy commit to a temp dir.
2. Drops in the regression tests from the fix branch → suite **fails**
   (length overflow + mid-word cuts reproduced).
3. Applies `patches/0001-*.patch` with `git apply`.
4. Re-runs the *full* suite → **passes**, existing tests included.

```sh
python -m unittest discover -s tests -v
```

Or manually:

```sh
cp -r upstream /tmp/check && cd /tmp/check
git apply ../patches/0001-fix-truncate-word-boundary-and-length.patch
python -m unittest discover -s tests -v
```

## Artefacts

| Path | What |
| --- | --- |
| `upstream/` | stringkit 0.3.0 at the buggy commit (main) |
| `patches/0001-fix-truncate-word-boundary-and-length.patch` | the fix as a `git format-patch` mail patch |
| `PR_DESCRIPTION.md` | the pull-request body |
| `tests/test_contribution.py` | automated before/after verification of the patch |
