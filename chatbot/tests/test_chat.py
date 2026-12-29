import pytest
from fastapi.testclient import TestClient

import app as chatbot
from utils import gemini_refiner


@pytest.fixture()
def client(monkeypatch):
    # No key: every test runs offline.
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr(gemini_refiner, "_client", None)
    with TestClient(chatbot.app) as test_client:
        yield test_client


def ask(client, message):
    response = client.post("/chat", json={"message": message})
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize(
    ("message", "language"),
    [
        ("How often should I irrigate wheat?", "en"),
        ("गेहूं को कितनी बार पानी देना चाहिए?", "hi"),
    ],
)
def test_faq_answers_without_gemini(client, message, language):
    body = ask(client, message)
    assert body["matched_intent"] == "wheat_irrigation"
    assert body["detected_language"] == language
    assert body["reply"]


def test_unknown_question_falls_back_to_helpline(client):
    assert "1800-180-1551" in ask(client, "qwerty zxcvb")["reply"]


def test_strong_match_is_refined_by_gemini(client, monkeypatch):
    monkeypatch.setattr(gemini_refiner, "_generate", lambda prompt: "refined")
    assert ask(client, "How often should I irrigate wheat?")["reply"] == "refined"
