"""
AgroWare Chatbot — Intent Matcher
Uses TF-IDF vectorization + cosine similarity to match user queries
to the closest intent in the knowledge base, per language.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils.preprocessing import normalize_text

logger = logging.getLogger(__name__)

# Supported language codes
SUPPORTED_LANGUAGES: list[str] = ["en", "hi", "pa", "hinglish"]

# Default similarity threshold
DEFAULT_THRESHOLD: float = 0.3


class IntentMatcher:
    """
    TF-IDF based intent matching engine.

    Maintains a separate TF-IDF vectorizer per language so that tokens
    from different scripts don't pollute each other's vocabulary space.
    """

    def __init__(self, dataset_path: str | Path) -> None:
        """
        Load the FAQ dataset and build per-language TF-IDF matrices.

        Args:
            dataset_path: Path to the agri_faq.json file.
        """
        self.dataset_path = Path(dataset_path)
        self._intents: list[dict[str, Any]] = []

        # Per-language vectorizers and matrices
        self._vectorizers: dict[str, TfidfVectorizer] = {}
        self._tfidf_matrices: dict[str, Any] = {}
        # Maps matrix row index → intent index in self._intents
        self._row_to_intent: dict[str, list[int]] = {}

        self._load_dataset()
        self._build_indices()

    def _load_dataset(self) -> None:
        """Load and validate the JSON knowledge base."""
        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"Dataset not found at {self.dataset_path}"
            )

        with open(self.dataset_path, "r", encoding="utf-8") as f:
            self._intents = json.load(f)

        logger.info("Loaded %d intents from %s", len(self._intents), self.dataset_path)

    def _build_indices(self) -> None:
        """Build TF-IDF vectorizer and matrix for each supported language."""
        for lang in SUPPORTED_LANGUAGES:
            corpus: list[str] = []
            row_map: list[int] = []

            for idx, intent in enumerate(self._intents):
                patterns = intent.get("patterns", {}).get(lang, [])
                for pattern in patterns:
                    normalized = normalize_text(pattern)
                    if normalized:
                        corpus.append(normalized)
                        row_map.append(idx)

            if not corpus:
                logger.warning("No patterns found for language: %s", lang)
                continue

            # Build TF-IDF matrix for this language.
            # Hinglish uses char n-grams for spelling-variant tolerance
            # (e.g. "sichai"/"sinchai" share most char n-grams).
            # Other languages use word-level analysis.
            if lang == "hinglish":
                vectorizer = TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    max_features=10000,
                    sublinear_tf=True,
                )
            else:
                vectorizer = TfidfVectorizer(
                    analyzer="word",
                    ngram_range=(1, 2),
                    max_features=5000,
                    sublinear_tf=True,
                )

            tfidf_matrix = vectorizer.fit_transform(corpus)

            self._vectorizers[lang] = vectorizer
            self._tfidf_matrices[lang] = tfidf_matrix
            self._row_to_intent[lang] = row_map

            logger.info(
                "Built TF-IDF index for '%s': %d documents, %d features",
                lang, len(corpus), len(vectorizer.get_feature_names_out()),
            )

    def match(
        self,
        query: str,
        language: str,
        threshold: float = DEFAULT_THRESHOLD,
    ) -> dict[str, Any] | None:
        """
        Match a user query to the best intent for the given language.

        Args:
            query:     User's input text (raw).
            language:  Language code ("en", "hi", "pa", "hinglish").
            threshold: Minimum cosine similarity to accept a match.

        Returns:
            A dict with keys: intent, response, confidence, language.
            Returns None if no match exceeds the threshold.
        """
        if language not in self._vectorizers:
            logger.warning("No TF-IDF index for language '%s'", language)
            return None

        normalized_query = normalize_text(query)
        if not normalized_query:
            return None

        vectorizer = self._vectorizers[language]
        tfidf_matrix = self._tfidf_matrices[language]
        row_map = self._row_to_intent[language]

        # Transform query into TF-IDF vector
        query_vec = vectorizer.transform([normalized_query])

        # Compute cosine similarity against all patterns
        similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()

        # Find best match
        best_idx = similarities.argmax()
        best_score = float(similarities[best_idx])

        if best_score < threshold:
            logger.info(
                "No match above threshold %.2f (best: %.4f) for query: '%s'",
                threshold, best_score, normalized_query,
            )
            return None

        intent_idx = row_map[best_idx]
        intent_data = self._intents[intent_idx]

        result: dict[str, Any] = {
            "intent": intent_data["intent"],
            "response": intent_data.get("responses", {}).get(language, ""),
            "confidence": round(best_score, 4),
            "language": language,
        }

        logger.info(
            "Matched intent '%s' with confidence %.4f for language '%s'",
            result["intent"], result["confidence"], language,
        )

        return result

    def get_all_intents(self) -> list[str]:
        """Return a list of all intent names in the dataset."""
        return [intent["intent"] for intent in self._intents]

    def reload(self) -> None:
        """Reload the dataset and rebuild all indices (hot-reload support)."""
        logger.info("Reloading dataset from %s", self.dataset_path)
        self._intents.clear()
        self._vectorizers.clear()
        self._tfidf_matrices.clear()
        self._row_to_intent.clear()
        self._load_dataset()
        self._build_indices()
