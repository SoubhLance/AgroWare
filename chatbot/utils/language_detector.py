"""
AgroWare Chatbot — Language Detector
Detects language from user input using Unicode script analysis
and Hinglish keyword heuristics. No external API calls.
"""

import re

# Common Hinglish keywords (romanized Hindi/Punjabi words)
HINGLISH_KEYWORDS: set[str] = {
    # Question words & common verbs
    "kya", "kaise", "kab", "kahan", "kisko", "karna", "karein",
    "hai", "hain", "ho", "tha", "nahi", "nhi", "hota",
    # Agriculture-specific
    "paani", "pani", "fasal", "kheti", "khet", "beej", "mitti",
    "gehu", "gehun", "chawal", "dhan", "sarson", "makka",
    "khad", "dawai", "keeda", "rog", "sinchai", "ugana",
    # Common connectors
    "ka", "ki", "ke", "ko", "se", "me", "mein", "par",
    "aur", "ya", "lekin", "agar", "toh", "bhi",
    "chahiye", "chahie", "dena", "lena", "batao", "bataye",
    "achha", "accha", "theek", "sahi", "karo", "karke",
}

# Minimum fraction of Hinglish keywords needed to classify as Hinglish
HINGLISH_MIN_RATIO: float = 0.2  # At least 20% of words must be Hinglish keywords


def _count_script_chars(text: str) -> dict[str, int]:
    """Count characters belonging to different Unicode script ranges."""
    counts: dict[str, int] = {"devanagari": 0, "gurmukhi": 0, "latin": 0}
    for char in text:
        cp = ord(char)
        if 0x0900 <= cp <= 0x097F:
            counts["devanagari"] += 1
        elif 0x0A00 <= cp <= 0x0A7F:
            counts["gurmukhi"] += 1
        elif (0x0041 <= cp <= 0x005A) or (0x0061 <= cp <= 0x007A):
            counts["latin"] += 1
    return counts


def _is_hinglish(text: str) -> bool:
    """
    Check if Latin-script text is Hinglish (romanized Hindi/Punjabi)
    by looking for common Hinglish keywords.
    """
    words = re.findall(r"[a-z]+", text.lower())
    if not words:
        return False

    hinglish_count = sum(1 for w in words if w in HINGLISH_KEYWORDS)
    ratio = hinglish_count / len(words)
    return ratio >= HINGLISH_MIN_RATIO


def detect_language(text: str) -> str:
    """
    Detect the language of the input text.

    Detection priority:
      1. Gurmukhi script present → "pa" (Punjabi)
      2. Devanagari script present → "hi" (Hindi)
      3. Latin-only text with Hinglish keywords → "hinglish"
      4. Default → "en" (English)

    Args:
        text: User input string.

    Returns:
        Language code: "en", "hi", "pa", or "hinglish".
    """
    if not text or not text.strip():
        return "en"

    counts = _count_script_chars(text)

    # Gurmukhi takes priority (Punjabi)
    if counts["gurmukhi"] > 0:
        return "pa"

    # Devanagari → Hindi
    if counts["devanagari"] > 0:
        return "hi"

    # Latin-only: check for Hinglish
    if counts["latin"] > 0 and _is_hinglish(text):
        return "hinglish"

    # Default to English
    return "en"
