import io

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import config
from app.main import app


def png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), "green").save(buffer, "PNG")
    return buffer.getvalue()


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def upstream(client, handler):
    client.app.state.http = httpx.AsyncClient(transport=httpx.MockTransport(handler))


def test_health_reports_loaded_model(client):
    assert client.get("/api/health").json() == {"status": "ok", "model_loaded": True}


def test_predict_returns_scores(client):
    response = client.post("/api/disease/predict", files={"image": ("leaf.png", png(), "image/png")})
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"]["class_name"] in client.app.state.classifier.class_names
    assert 0 <= body["prediction"]["confidence"] <= 1
    assert len(body["alternatives"]) == 2


def test_predict_rejects_non_image(client):
    response = client.post("/api/disease/predict", files={"image": ("leaf.png", b"not an image", "image/png")})
    assert response.status_code == 400


def test_predict_rejects_large_upload(client, monkeypatch):
    monkeypatch.setattr(config, "MAX_UPLOAD_BYTES", 10)
    response = client.post("/api/disease/predict", files={"image": ("leaf.png", png(), "image/png")})
    assert response.status_code == 413


def test_remedy_lookup(client):
    classifier = client.app.state.classifier
    assert classifier._remedy("Potato_Late_Blight", "hi").chemical_control
    assert classifier._remedy("Wheat_Stripe_Rust", "en").prevention  # stored as Wheat_Yellow_Rust
    assert classifier._remedy("Tomato_Target_Spot", "en") is None


def test_chat_is_forwarded(client):
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        return httpx.Response(200, json={"reply": "Hi", "detected_language": "en"})

    upstream(client, handler)
    response = client.post("/api/chat", json={"message": "hello"})
    assert response.json()["reply"] == "Hi"
    assert seen["url"] == f"{config.CHATBOT_URL}/chat"


def test_upstream_failures_become_gateway_errors(client):
    upstream(client, lambda request: httpx.Response(503))
    assert client.post("/api/chat", json={"message": "hello"}).status_code == 502

    def timeout(request):
        raise httpx.ReadTimeout("slow")

    upstream(client, timeout)
    body = {"location": "Punjab", "month": 10}
    assert client.post("/api/crops/recommend", json=body).status_code == 504


def test_crop_request_is_validated(client):
    assert client.post("/api/crops/recommend", json={"location": "Punjab", "month": 13}).status_code == 422
