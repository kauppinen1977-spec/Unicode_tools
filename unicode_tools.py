"""
unicode_tools.py

Utilities for Unicode-aware string handling and robust float parsing.

Features:
- Unicode normalization (NFC/NFKC/NFD/NFKD) and optional diacritic stripping.
- Approximate grapheme counting (base character + combining marks).
- Chunk iteration for very long strings.
- Float parsing that recognizes positive/negative infinity.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import unicodedata
from typing import Iterator


@dataclass(frozen=True)
class FloatParseResult:
    """Result container for parsed floating-point values."""

    value: float
    is_infinite: bool
    sign: int


def strip_leading_characters(text: str, chars: str) -> str:
    """Strip any leading characters that appear in `chars`.

    This is useful for removing leading punctuation/markers while keeping
    the rest of the Unicode text intact.

    Args:
        text: Input string (Unicode).
        chars: Characters to remove from the start of `text`.

    Returns:
        Text with leading characters stripped.
    """
    if not chars:
        return text

    i = 0
    while i < len(text) and text[i] in chars:
        i += 1
    return text[i:]


def normalize_text(text: str, form: str = "NFC", strip_diacritics: bool = False) -> str:
    """Normalize Unicode text and optionally remove diacritics.

    Args:
        text: Input text (may include multilingual characters and emoji).
        form: Unicode normalization form: NFC, NFKC, NFD, NFKD.
        strip_diacritics: If True, removes combining marks after decomposition.

    Returns:
        Normalized text (and optionally diacritic-free).

    Raises:
        ValueError: If `form` is not a valid normalization form.
    """
    valid_forms = {"NFC", "NFKC", "NFD", "NFKD"}
    if form not in valid_forms:
        raise ValueError(f"Invalid normalization form: {form}")

    normalized = unicodedata.normalize(form, text)
    if not strip_diacritics:
        return normalized

    decomposed = unicodedata.normalize("NFD", normalized)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def iter_chunks(text: str, chunk_size: int = 1024) -> Iterator[str]:
    """Yield a long string as fixed-size chunks.

    Args:
        text: Input string.
        chunk_size: Chunk size in characters; must be > 0.

    Yields:
        Successive slices of `text`.

    Raises:
        ValueError: If `chunk_size` is not positive.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    for start in range(0, len(text), chunk_size):
        yield text[start : start + chunk_size]


def count_graphemes(text: str) -> int:
    """Count an approximation of grapheme clusters in Unicode text.

    Full grapheme clustering requires Unicode UAX #29. This function provides a
    practical approximation: any non-combining character starts a new grapheme,
    while combining marks attach to the previous character.

    Args:
        text: Input text (may include combining marks and emoji).

    Returns:
        Approximate grapheme count.
    """
    count = 0
    started = False

    for ch in text:
        is_combining = unicodedata.combining(ch) != 0
        if not is_combining:
            count += 1
            started = True
        elif not started:
            # If the string starts with a combining mark, count it as one unit.
            count += 1
            started = True

    return count


def parse_float(value: str) -> FloatParseResult:
    """Parse a float from a string and classify infinities.

    Accepts typical float strings and common infinity spellings:
    inf, +inf, -inf, infinity, +infinity, -infinity (case-insensitive).

    Args:
        value: String to parse.

    Returns:
        FloatParseResult including whether the value is infinite and its sign.

    Raises:
        ValueError: If the input cannot be parsed as a float.
    """
    raw = value.strip().lower()

    if raw in {"inf", "+inf", "infinity", "+infinity"}:
        return FloatParseResult(value=math.inf, is_infinite=True, sign=1)
    if raw in {"-inf", "-infinity"}:
        return FloatParseResult(value=-math.inf, is_infinite=True, sign=-1)

    parsed = float(value)
    if math.isinf(parsed):
        return FloatParseResult(
            value=parsed,
            is_infinite=True,
            sign=1 if parsed > 0 else -1,
        )

    return FloatParseResult(value=parsed, is_infinite=False, sign=0)


def safe_ratio(numerator: float, denominator: float) -> float:
    """Compute a ratio while handling infinities and division edge cases.

    Behaviors:
    - finite / 0 -> +/-inf depending on numerator sign
    - 0 / 0 -> nan
    - inf / inf -> nan
    - inf / finite -> +/-inf
    - finite / inf -> 0.0 (preserving sign)

    Args:
        numerator: Numerator value (may be +/-inf).
        denominator: Denominator value (may be +/-inf).

    Returns:
        Ratio result (may be inf or nan).
    """
    if math.isinf(numerator) and math.isinf(denominator):
        return math.nan

    if denominator == 0.0:
        if numerator == 0.0:
            return math.nan
        return math.copysign(math.inf, numerator)

    if math.isinf(numerator) and not math.isinf(denominator):
        return math.copysign(math.inf, numerator * denominator)

    if not math.isinf(numerator) and math.isinf(denominator):
        return math.copysign(0.0, numerator)

    return numerator / denominator
