"""
AgroWare Chatbot — Text Preprocessing
Normalizes user input across English, Hindi, Punjabi, and Hinglish.
"""

import re
import unicodedata


def normalize_text(text: str) -> str:
    """
    Normalize input text for intent matching.

    Steps:
      1. Unicode NFC normalization (canonical composition).
      2. Lowercase (only affects Latin characters).
      3. Remove punctuation while preserving Devanagari, Gurmukhi,
         Latin letters, digits, and whitespace.
      4. Collapse multiple spaces into one and strip edges.

    Args:
        text: Raw user input string.

    Returns:
        Cleaned, normalized string ready for TF-IDF vectorization.
    """
    if not text or not text.strip():
        return ""

    # Step 1: Unicode canonical normalization
    text = unicodedata.normalize("NFC", text)

    # Step 2: Lowercase
    text = text.lower()

    # Step 3: Keep Devanagari (U+0900-097F), Gurmukhi (U+0A00-0A7F),
    # Latin letters, digits, and whitespace. This uses explicit Unicode
    # ranges instead of \w because \w does NOT match combining marks
    # (Unicode category M), which strips Hindi matras like  े ू ं and
    # corrupts words (e.g. "गेहूं" → "गह").
    text = re.sub(
        r"[^\u0900-\u097F\u0A00-\u0A7Fa-z0-9\s]", " ", text
    )

    # Step 4: Collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text
