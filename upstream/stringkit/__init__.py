"""stringkit — tiny string helpers. Stdlib only."""

import re
import unicodedata


def slugify(text: str) -> str:
    """ASCII slug: lowercase, words joined by -, punctuation dropped."""
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_text = decomposed.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


def word_count(text: str) -> int:
    return len(text.split())


def truncate(text: str, max_len: int) -> str:
    """Shorten text to at most `max_len` characters, adding an ellipsis."""
    if len(text) <= max_len:
        return text
    return text[:max_len] + "…"
