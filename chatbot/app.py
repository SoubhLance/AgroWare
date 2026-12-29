"""
AgroWare — Farmer-Centric Multilingual Agriculture Chatbot
FastAPI Application Entry Point

Supports: English, Hindi, Punjabi (Gurmukhi), Hinglish
Uses TF-IDF + Cosine Similarity for intent matching.
Gemini API refines high-confidence responses for clarity.
"""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from utils.intent_matcher import IntentMatcher, SUPPORTED_LANGUAGES
from utils.language_detector import detect_language
from utils.gemini_refiner import (
    refine_with_gemini,
    gemini_safe_fallback,
    GEMINI_CONFIDENCE_THRESHOLD,
)

# ---------------------------------------------------------------------------
# Load environment variables (.env)
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger("agroware")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "dataset" / "agri_faq.json"

# ---------------------------------------------------------------------------
# Global intent matcher (loaded once at startup)
# ---------------------------------------------------------------------------
intent_matcher: IntentMatcher | None = None


# ---------------------------------------------------------------------------
# Lifespan — load model on startup
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the intent matcher when the app starts."""
    global intent_matcher
    logger.info("Loading AgroWare intent matcher...")
    intent_matcher = IntentMatcher(DATASET_PATH)
    logger.info(
        "AgroWare ready — %d intents loaded", len(intent_matcher.get_all_intents())
    )
    yield
    logger.info("AgroWare shutting down.")


# ---------------------------------------------------------------------------
# FastAPI App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="AgroWare Chatbot",
    description=(
        "Farmer-centric multilingual agriculture chatbot. "
        "Supports English, Hindi, Punjabi, and Hinglish. "
        "Uses TF-IDF + cosine similarity for intent matching."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow all origins for development — tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Pydantic Models
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    """Incoming chat message from the user."""

    message: str = Field(..., min_length=1, description="User's query text")
    language: str | None = Field(
        None,
        description=(
            "Optional language override. "
            "Supported: en, hi, pa, hinglish. "
            "If omitted, language is auto-detected."
        ),
    )


class ChatResponse(BaseModel):
    """Response returned by the chatbot."""

    reply: str
    detected_language: str
    matched_intent: str | None = None
    confidence: float | None = None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"])
async def root() -> dict[str, str]:
    """Health check / welcome endpoint."""
    return {
        "service": "AgroWare Chatbot",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/languages", tags=["Info"])
async def get_languages() -> dict[str, Any]:
    """Return supported languages with descriptions."""
    return {
        "supported_languages": {
            "en": "English",
            "hi": "Hindi (हिन्दी)",
            "pa": "Punjabi (ਪੰਜਾਬੀ)",
            "hinglish": "Hinglish (Roman Hindi)",
        },
        "default_detection": "auto",
    }


@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
def chat(request: ChatRequest) -> ChatResponse:
    """
    Main chat endpoint.

    - Auto-detects language if `language` is not provided.
    - Matches the user query to the best intent using TF-IDF.
    - Returns a localized fallback if no intent matches.
    """
    assert intent_matcher is not None, "IntentMatcher not initialized"

    user_message = request.message.strip()

    # --- Language resolution ---
    if request.language and request.language in SUPPORTED_LANGUAGES:
        language = request.language
    else:
        language = detect_language(user_message)

    logger.info("Query: '%s' | Language: %s", user_message, language)

    # --- Intent matching ---
    result = intent_matcher.match(query=user_message, language=language)

    # --- Confidence-gated routing ---

    if result is None or result["confidence"] < 0.3:
        # TIER 1: No match or very low confidence → Gemini Safe Fallback
        score = result["confidence"] if result else 0.0
        logger.info(
            "Score %.4f < 0.30 — routing to Gemini safe fallback", score
        )
        safe_reply = gemini_safe_fallback(
            user_query=user_message,
            language=language,
        )
        return ChatResponse(
            reply=safe_reply,
            detected_language=language,
            matched_intent=result["intent"] if result else None,
            confidence=result["confidence"] if result else None,
        )

    elif result["confidence"] <= GEMINI_CONFIDENCE_THRESHOLD:
        # TIER 2: Medium confidence → Return raw JSON response (no Gemini)
        logger.info(
            "Score %.4f in [0.30, %.2f] — returning raw JSON response",
            result["confidence"], GEMINI_CONFIDENCE_THRESHOLD,
        )
        return ChatResponse(
            reply=result["response"],
            detected_language=language,
            matched_intent=result["intent"],
            confidence=result["confidence"],
        )

    else:
        # TIER 3: High confidence → Gemini Refinement
        logger.info(
            "Score %.4f > %.2f — refining with Gemini",
            result["confidence"], GEMINI_CONFIDENCE_THRESHOLD,
        )
        refined_reply = refine_with_gemini(
            user_query=user_message,
            intent=result["intent"],
            structured_reply=result["response"],
            language=language,
        )
        return ChatResponse(
            reply=refined_reply,
            detected_language=language,
            matched_intent=result["intent"],
            confidence=result["confidence"],
        )


@app.post("/reload", tags=["Admin"])
async def reload_dataset() -> dict[str, str]:
    """
    Hot-reload the FAQ dataset without restarting the server.
    Useful after editing agri_faq.json.
    """
    assert intent_matcher is not None, "IntentMatcher not initialized"
    intent_matcher.reload()
    return {
        "status": "reloaded",
        "intents_count": str(len(intent_matcher.get_all_intents())),
    }
