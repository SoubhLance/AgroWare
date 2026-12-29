"""
AgroWare Chatbot — Gemini Response Refiner & Safe Fallback
Two modes of Gemini usage:
  Mode A: Refinement     — improves clarity of matched FAQ responses (score > 0.55)
  Mode B: Safe Fallback  — cautious general answer for unmatched queries (score < 0.3)
"""

from __future__ import annotations

import logging
import os

from google import genai
from google.genai import types

logger = logging.getLogger("agroware.gemini")

# ---------------------------------------------------------------------------
# Confidence thresholds
# ---------------------------------------------------------------------------
GEMINI_CONFIDENCE_THRESHOLD: float = 0.55

# ---------------------------------------------------------------------------
# Language display names (for prompts)
# ---------------------------------------------------------------------------
_LANG_NAMES: dict[str, str] = {
    "en": "English",
    "hi": "Hindi",
    "pa": "Punjabi (Gurmukhi)",
    "hinglish": "Hinglish (Romanized Hindi)",
}

# ---------------------------------------------------------------------------
# Gemini client (lazy-initialized)
# ---------------------------------------------------------------------------
DEFAULT_MODEL = "gemini-3.5-flash-lite"
_TIMEOUT_MS = 20_000
_client: genai.Client | None = None


def _generate(prompt: str) -> str:
    """Send a prompt to Gemini and return its text ("" if there is none)."""
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        _client = genai.Client(
            api_key=api_key, http_options=types.HttpOptions(timeout=_TIMEOUT_MS)
        )
    response = _client.models.generate_content(
        model=os.getenv("GEMINI_MODEL") or DEFAULT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.3, max_output_tokens=1024),
    )
    return (response.text or "").strip()


# ---------------------------------------------------------------------------
# Mode A: Refinement (score > 0.55)
# ---------------------------------------------------------------------------
def refine_with_gemini(
    user_query: str,
    intent: str,
    structured_reply: str,
    language: str,
) -> str:
    """
    Refine a structured chatbot response using Gemini.

    Gemini acts ONLY as a clarity enhancer — it must not add new facts,
    hallucinate, or change the meaning of the original response.

    Args:
        user_query:       The original user question.
        intent:           The matched intent name.
        structured_reply: The raw response from the JSON knowledge base.
        language:         Detected/overridden language code.

    Returns:
        Refined response text. Falls back to the original reply on error.
    """
    lang_name = _LANG_NAMES.get(language, language)

    prompt = f"""You are a response refinement assistant for a farmer-centric agriculture chatbot.

Your ONLY job is to improve the CLARITY and READABILITY of the given structured response.

STRICT RULES:
- Do NOT add any new agricultural facts or information.
- Do NOT hallucinate or invent data.
- Do NOT change the meaning of the response.
- Keep the response in {lang_name}.
- Make it conversational, warm, and easy for a farmer to understand.
- Keep it concise — do not make it longer than necessary.

---

User Question: {user_query}
Detected Language: {lang_name}
Matched Intent: {intent}
Structured Response: {structured_reply}

---

Provide ONLY the refined response text below, nothing else:"""

    try:
        refined = _generate(prompt)

        if refined:
            logger.info("Gemini refined response for intent '%s'", intent)
            return refined
        else:
            logger.warning("Gemini returned empty response, using original")
            return structured_reply

    except Exception as e:
        logger.error("Gemini refinement failed: %s", e)
        return structured_reply


# ---------------------------------------------------------------------------
# Mode B: Safe Fallback (score < 0.3)
# ---------------------------------------------------------------------------
def gemini_safe_fallback(
    user_query: str,
    language: str,
) -> str:
    """
    Generate a cautious, agriculture-safe response for unmatched queries.

    Used when the intent matcher confidence is below 0.3 (no FAQ match).
    Gemini provides a general, safe answer while avoiding hallucination,
    specific dosages, or medical-level claims.

    Args:
        user_query: The original user question.
        language:   Detected/overridden language code.

    Returns:
        A cautious Gemini-generated answer, or a minimal generic message on error.
    """
    lang_name = _LANG_NAMES.get(language, language)

    # Minimal fallback if Gemini itself fails (no legacy static messages)
    _EMERGENCY_FALLBACK: dict[str, str] = {
        "en": "I could not find a verified answer. Please consult your local agricultural officer or call Kisan Call Centre at 1800-180-1551.",
        "hi": "मुझे सत्यापित उत्तर नहीं मिला। कृपया अपने स्थानीय कृषि अधिकारी से संपर्क करें या किसान कॉल सेंटर 1800-180-1551 पर कॉल करें।",
        "pa": "ਮੈਨੂੰ ਤਸਦੀਕਸ਼ੁਦਾ ਜਵਾਬ ਨਹੀਂ ਮਿਲਿਆ। ਕਿਰਪਾ ਕਰਕੇ ਆਪਣੇ ਸਥਾਨਕ ਖੇਤੀਬਾੜੀ ਅਧਿਕਾਰੀ ਨਾਲ ਸੰਪਰਕ ਕਰੋ ਜਾਂ ਕਿਸਾਨ ਕਾਲ ਸੈਂਟਰ 1800-180-1551 'ਤੇ ਕਾਲ ਕਰੋ।",
        "hinglish": "Mujhe verified jawab nahi mila. Kripya apne local agriculture officer se sampark karein ya Kisan Call Centre 1800-180-1551 par call karein.",
    }

    prompt = f"""You are a cautious agricultural assistant for Indian farmers.

The following question was asked but it did NOT match any verified FAQ data in our knowledge base.

STRICT SAFETY RULES:
- You are ONLY allowed to answer agriculture-related questions.
- If the question is NOT about agriculture, politely say you can only help with farming topics.
- Give a general, helpful answer based on common agricultural knowledge.
- Do NOT give specific pesticide names, chemical dosages, or quantities.
- Do NOT make medical-level or veterinary claims.
- Do NOT invent statistics, government scheme details, or prices.
- If you are unsure, suggest the farmer consult their local Krishi Vigyan Kendra (KVK) or agricultural officer.
- Keep the answer concise (3-5 sentences max).
- Respond in {lang_name}.
- Be warm, respectful, and supportive — the user is a farmer seeking help.

---

Farmer's Question: {user_query}
Response Language: {lang_name}

---

Provide ONLY your cautious answer below, nothing else:"""

    try:
        answer = _generate(prompt)

        if answer:
            logger.info("Gemini safe fallback generated for query: '%s'", user_query[:50])
            return answer
        else:
            logger.warning("Gemini safe fallback returned empty, using emergency fallback")
            return _EMERGENCY_FALLBACK.get(language, _EMERGENCY_FALLBACK["en"])

    except Exception as e:
        logger.error("Gemini safe fallback failed: %s", e)
        return _EMERGENCY_FALLBACK.get(language, _EMERGENCY_FALLBACK["en"])
