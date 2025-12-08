"""Text utilities for the HLAN project.

These helpers cover basic normalization and tokenization so the rest of the
project can focus on higher-level analysis.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List


_WHITESPACE_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"[\w']+")


def normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace and strip surrounding spaces.

    Args:
        text: Arbitrary user-provided text.

    Returns:
        Text with redundant whitespace collapsed to a single space and trimmed.
    """

    return _WHITESPACE_RE.sub(" ", text).strip()


def tokenize_words(text: str) -> List[str]:
    """Split text into lowercase word tokens.

    Args:
        text: Text to tokenize.

    Returns:
        List of lowercase words. Punctuation is ignored and contractions are
        kept (e.g., "don't" -> "don't").
    """

    normalized = normalize_whitespace(text).lower()
    return _WORD_RE.findall(normalized)


def word_frequencies(text: str) -> Dict[str, int]:
    """Calculate word frequencies for the supplied text.

    Args:
        text: Text to analyze.

    Returns:
        Mapping of token -> count.
    """

    tokens = tokenize_words(text)
    return dict(Counter(tokens))
