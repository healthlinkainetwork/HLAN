"""Text utilities for the HLAN project.

These helpers cover basic normalization and tokenization so the rest of the
project can focus on higher-level analysis.
"""

from __future__ import annotations

import hashlib
import re
from collections import Counter, deque
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Sequence, Set

from urllib import request
from urllib.parse import urlparse


_WHITESPACE_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"[\w']+")

# Small built-in sets of common English stopwords to avoid pulling in external
# dependencies for now. The presets can be expanded as needs become clearer.
DEFAULT_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "in",
    "into",
    "is",
    "it",
    "no",
    "not",
    "of",
    "on",
    "or",
    "such",
    "that",
    "the",
    "their",
    "then",
    "there",
    "these",
    "they",
    "this",
    "to",
    "was",
    "will",
    "with",
}

STOPWORD_PRESETS: dict[str, set[str]] = {
    "minimal": DEFAULT_STOPWORDS,
    "extended": DEFAULT_STOPWORDS
    | {
        "about",
        "after",
        "again",
        "all",
        "also",
        "any",
        "because",
        "could",
        "did",
        "do",
        "does",
        "down",
        "even",
        "every",
        "had",
        "has",
        "have",
        "her",
        "his",
        "just",
        "like",
        "more",
        "most",
        "one",
        "only",
        "other",
        "our",
        "out",
        "over",
        "said",
        "she",
        "some",
        "than",
        "their",
        "them",
        "there",
        "they",
        "two",
        "under",
        "up",
        "us",
        "very",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "who",
        "you",
        "your",
    },
    "tech": DEFAULT_STOPWORDS
    | {
        "api",
        "application",
        "applications",
        "code",
        "data",
        "database",
        "dev",
        "developer",
        "developers",
        "development",
        "endpoint",
        "feature",
        "features",
        "http",
        "https",
        "request",
        "requests",
        "response",
        "service",
        "services",
        "software",
        "system",
        "systems",
        "tool",
        "tools",
    },
    "finance": DEFAULT_STOPWORDS
    | {
        "account",
        "accounts",
        "agreement",
        "agreements",
        "asset",
        "assets",
        "bank",
        "banks",
        "capital",
        "cash",
        "compliance",
        "credit",
        "currency",
        "debt",
        "deposit",
        "deposits",
        "equity",
        "equities",
        "finance",
        "financial",
        "fund",
        "funds",
        "investment",
        "investments",
        "loan",
        "loans",
        "market",
        "markets",
        "payment",
        "payments",
        "portfolio",
        "portfolios",
        "risk",
        "securities",
        "security",
        "stock",
        "stocks",
        "trade",
        "trades",
        "trading",
        "transaction",
        "transactions",
    },
    "healthcare": DEFAULT_STOPWORDS
    | {
        "appointment",
        "care",
        "clinical",
        "doctor",
        "doctors",
        "health",
        "hospital",
        "hospitals",
        "insurance",
        "medical",
        "medicine",
        "nurse",
        "nurses",
        "patient",
        "patients",
        "prescription",
        "provider",
        "providers",
        "treatment",
        "treatments",
        "visit",
        "visits",
    },
}


_STEM_SUFFIXES = (
    "ing",
    "ed",
    "ly",
    "es",
    "s",
)

_LEMMA_EXCEPTIONS = {
    "mice": "mouse",
    "geese": "goose",
    "children": "child",
    "teeth": "tooth",
    "feet": "foot",
    "men": "man",
    "women": "woman",
    "better": "good",
    "best": "good",
    "worse": "bad",
    "knives": "knife",
    "wives": "wife",
    "leaves": "leaf",
    "lives": "life",
    "indices": "index",
    "indexes": "index",
    "data": "datum",
    "analyses": "analysis",
    "criteria": "criterion",
    "phenomena": "phenomenon",
    "people": "person",
    "stories": "story",
    "diagnoses": "diagnosis",
    "matrices": "matrix",
    "vertices": "vertex",
    "bacteria": "bacterium",
    "media": "medium",
    "securities": "security",
    "equities": "equity",
    "technologies": "technology",
    "went": "go",
    "gone": "go",
}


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


def filter_stopwords(tokens: Sequence[str], stopwords: Iterable[str] | None = None) -> List[str]:
    """Drop stopwords from the provided token sequence."""

    if not stopwords:
        return list(tokens)

    stopword_set = {word.lower() for word in stopwords}
    return [token for token in tokens if token.lower() not in stopword_set]


def load_stopword_presets(names: Sequence[str], warnings: List[str] | None = None) -> Set[str]:
    """Return the union of built-in stopword presets.

    Unknown names are ignored with a warning so the caller can surface feedback
    without interrupting execution.
    """

    warnings = warnings if warnings is not None else []
    collected: set[str] = set()

    for name in names:
        preset = STOPWORD_PRESETS.get(name)
        if preset is None:
            warnings.append(f"Unknown stopword preset '{name}' was ignored.")
            continue
        collected.update(preset)

    return collected


def load_stopwords(paths: Sequence[str | Path], warnings: List[str] | None = None) -> Set[str]:
    """Load stopwords from files or directories.

    Each file is treated as a newline-delimited list of stopwords. Directories
    are scanned non-recursively for files; hidden files are ignored to avoid
    accidentally pulling in editor state.

    Args:
        paths: Files or directories to load.
        warnings: Optional list to populate with user-facing warnings (e.g.,
            missing or empty files). A new list is created when not provided.
    """

    collected: set[str] = set()
    warnings = warnings if warnings is not None else []

    for raw_path in paths:
        path = Path(raw_path)
        if not path.exists():
            warnings.append(f"Stopword path '{path}' does not exist; skipping.")
            continue
        if path.is_dir():
            loaded = _load_stopword_directory(path, warnings)
            collected.update(loaded)
        elif path.is_file():
            words = _load_stopword_file(path)
            if not words:
                warnings.append(f"Stopword file '{path}' is empty; skipping.")
            collected.update(words)
        else:
            warnings.append(f"Stopword path '{path}' is not a file or directory; skipping.")

    return collected


def fetch_stopwords(
    urls: Sequence[str],
    warnings: List[str] | None = None,
    cache_dir: Path | str | None = None,
    refresh_cache: bool = False,
) -> Set[str]:
    """Fetch stopword lists from URLs with optional caching.

    The URLs are expected to return newline-delimited stopwords. Failures add a
    warning and continue so CLI users see feedback but still receive results
    from other sources. When ``cache_dir`` is provided, results are cached by
    URL and reused unless ``refresh_cache`` is set.
    """

    warnings = warnings if warnings is not None else []
    collected: set[str] = set()
    cache_root = Path(cache_dir) if cache_dir else None

    for url in urls:
        cache_path: Path | None = _cache_path_for_url(url, cache_root) if cache_root else None
        cached_content: str | None = None
        if cache_path and cache_path.exists():
            cached_content = cache_path.read_text(encoding="utf-8")

        fetched_content: str | None = None
        if cached_content is None or refresh_cache:
            try:
                with request.urlopen(url, timeout=5) as response:  # nosec B310
                    fetched_content = response.read().decode("utf-8")
            except Exception as exc:  # pragma: no cover - exercised via tests
                if cached_content is None:
                    warnings.append(f"Failed to fetch stopwords from '{url}': {exc}")
                else:
                    warnings.append(
                        f"Failed to refresh stopwords from '{url}', using cached content instead: {exc}"
                    )

        content = fetched_content or cached_content
        if content is None:
            continue

        if fetched_content is not None and cache_path:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(fetched_content, encoding="utf-8")

        words = {line.strip().lower() for line in content.splitlines() if line.strip()}
        if not words:
            warnings.append(f"Stopword URL '{url}' returned no content; skipping.")
        collected.update(words)

    return collected


def stream_frequencies(
    lines: Iterable[str],
    n: int = 1,
    stopwords: Iterable[str] | None = None,
    stemmer: Callable[[str], str] | None = None,
    lemmatizer: Callable[[str], str] | None = None,
) -> Dict[str, int]:
    """Count token or n-gram frequencies from a streaming text source.

    This helper avoids loading the entire text into memory and supports the
    same stopword, stemming, and lemmatization pipeline as the non-streaming
    helpers.
    """

    if n <= 0:
        raise ValueError("n must be a positive integer")

    stopword_set = {word.lower() for word in stopwords} if stopwords else set()
    stemmer = stemmer or (lambda token: token)
    lemmatizer = lemmatizer or (lambda token: token)

    counter: Counter[str] = Counter()
    window: deque[str] = deque(maxlen=n) if n > 1 else deque()

    for line in lines:
        tokens = tokenize_words(line)
        for token in tokens:
            if stopword_set and token.lower() in stopword_set:
                continue

            stemmed = stemmer(token) if stemmer else token
            lemma = lemmatizer(stemmed) if lemmatizer else stemmed

            if n == 1:
                counter[lemma] += 1
            else:
                window.append(lemma)
                if len(window) == n:
                    counter[" ".join(window)] += 1

    return dict(counter)


def _cache_path_for_url(url: str, cache_root: Path) -> Path:
    parsed = urlparse(url)
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    basename = Path(parsed.path).name or "stopwords"
    return cache_root / f"{basename}-{digest}.txt"


def _load_stopword_directory(path: Path, warnings: List[str]) -> Set[str]:
    collected: set[str] = set()
    files = [child for child in path.iterdir() if child.is_file() and not child.name.startswith(".")]
    if not files:
        warnings.append(f"Stopword directory '{path}' contained no files; skipping.")
        return collected

    for child in files:
        words = _load_stopword_file(child)
        if not words:
            warnings.append(f"Stopword file '{child}' is empty; skipping.")
        collected.update(words)

    return collected


def _load_stopword_file(path: Path) -> Set[str]:
    return {
        line.strip().lower()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }


def stem_token(token: str) -> str:
    """Apply a lightweight stemming heuristic to a token.

    This avoids external dependencies by using simple suffix trimming rules.
    """

    for suffix in _STEM_SUFFIXES:
        if token.endswith(suffix) and len(token) > len(suffix) + 2:
            stem = token[: -len(suffix)]
            # Collapse duplicated trailing consonants (e.g., running -> run).
            if len(stem) > 3 and stem[-1] == stem[-2]:
                stem = stem[:-1]
            return stem
    return token


def stem_tokens(tokens: Sequence[str], stemmer: Callable[[str], str] | None = None) -> List[str]:
    """Stem tokens with the provided stemmer or the built-in heuristic."""

    if stemmer is None:
        stemmer = stem_token
    return [stemmer(token) for token in tokens]


def lemmatize_token(token: str) -> str:
    """Apply a tiny lemmatization heuristic without heavy dependencies."""

    lowered = token.lower()
    if lowered in _LEMMA_EXCEPTIONS:
        return _LEMMA_EXCEPTIONS[lowered]
    if lowered.endswith("ies") and len(lowered) > 4:
        return lowered[:-3] + "y"
    if lowered.endswith("ves") and len(lowered) > 4:
        return lowered[:-3] + "f"
    if lowered.endswith("men") and len(lowered) > 4:
        return lowered[:-3] + "man"
    if lowered.endswith("s") and len(lowered) > 3 and not lowered.endswith("ss"):
        return lowered[:-1]
    return lowered


def lemmatize_tokens(
    tokens: Sequence[str], lemmatizer: Callable[[str], str] | None = None
) -> List[str]:
    """Lemmatize tokens with the provided function or the built-in heuristic."""

    if lemmatizer is None:
        lemmatizer = lemmatize_token
    return [lemmatizer(token) for token in tokens]


def word_frequencies(
    text: str,
    stopwords: Iterable[str] | None = None,
    stemmer: Callable[[str], str] | None = None,
    lemmatizer: Callable[[str], str] | None = None,
) -> Dict[str, int]:
def word_frequencies(text: str) -> Dict[str, int]:
    """Calculate word frequencies for the supplied text.

    Args:
        text: Text to analyze.
        stopwords: Stopwords to remove before counting. If ``None`` or empty,
            tokens are counted as-is.
        stemmer: Optional callable used to stem tokens after stopword removal.
        lemmatizer: Optional callable used to lemmatize tokens after stemming.

    Returns:
        Mapping of token -> count.
    """

    tokens = tokenize_words(text)
    filtered = filter_stopwords(tokens, stopwords)
    transformed = stem_tokens(filtered, stemmer) if stemmer else filtered
    if lemmatizer:
        transformed = lemmatize_tokens(transformed, lemmatizer)
    return dict(Counter(transformed))


def count_tokens(tokens: Sequence[str]) -> Dict[str, int]:
    """Count occurrences in a token sequence."""

    return dict(Counter(tokens))


def ngram_tokens(tokens: Sequence[str], n: int) -> List[str]:
    """Create whitespace-joined n-gram tokens from a base token sequence."""

    if n <= 0:
        raise ValueError("n must be a positive integer")
    if n == 1:
        return list(tokens)

    return [" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]


def ngram_frequencies(
    text: str,
    n: int = 2,
    stopwords: Iterable[str] | None = None,
    stemmer: Callable[[str], str] | None = None,
    lemmatizer: Callable[[str], str] | None = None,
) -> Dict[str, int]:
    """Calculate n-gram frequencies for the supplied text.

    Args:
        text: Text to analyze.
        n: Size of each n-gram. Must be positive.
        stopwords: Optional stopwords to remove before generating n-grams.
        stemmer: Optional callable used to stem tokens after stopword removal.
        lemmatizer: Optional callable used to lemmatize tokens after stemming.

    Returns:
        Mapping of whitespace-joined n-gram -> count.
    """

    if n <= 0:
        raise ValueError("n must be a positive integer")

    tokens = tokenize_words(text)
    filtered = filter_stopwords(tokens, stopwords)
    stemmed = stem_tokens(filtered, stemmer) if stemmer else filtered
    transformed = lemmatize_tokens(stemmed, lemmatizer) if lemmatizer else stemmed
    grams = ngram_tokens(transformed, n)
    return dict(Counter(grams))
    return dict(Counter(tokens))
