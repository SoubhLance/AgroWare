"""AgroWare API: the only service the frontend talks to.

Runs the disease model itself and forwards chat and crop requests.
"""

import logging
from contextlib import asynccontextmanager
from typing import Any

import httpx
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .disease import DiseaseClassifier, InvalidImageError
from .schemas import (
    ChatRequest,
    ChatResponse,
    CropRequest,
    DiseaseResponse,
    HealthResponse,
    Language,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger("agroware.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        app.state.classifier = DiseaseClassifier()
    except Exception:
        # Chat and crop advice still work without the model.
        logger.exception("Disease model could not be loaded from %s", config.MODEL_PATH)
        app.state.classifier = None
    async with httpx.AsyncClient(timeout=config.UPSTREAM_TIMEOUT) as client:
        app.state.http = client
        yield


app = FastAPI(title="AgroWare API", version="2.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


async def _forward(request: Request, name: str, url: str, payload: dict[str, Any]) -> Any:
    try:
        response = await request.app.state.http.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException as exc:
        raise HTTPException(504, f"The {name} service took too long to respond.") from exc
    except (httpx.HTTPError, ValueError) as exc:
        logger.error("%s request failed: %s", name, exc)
        raise HTTPException(502, f"The {name} service is unavailable.") from exc


@app.get("/api/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    loaded = request.app.state.classifier is not None
    return HealthResponse(status="ok" if loaded else "degraded", model_loaded=loaded)


@app.post("/api/disease/predict", response_model=DiseaseResponse)
def predict_disease(
    request: Request, image: UploadFile = File(...), language: Language = Form("en")
) -> DiseaseResponse:
    classifier = request.app.state.classifier
    if classifier is None:
        raise HTTPException(503, "The disease model is not loaded.")
    data = image.file.read(config.MAX_UPLOAD_BYTES + 1)
    if len(data) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(413, f"Image is larger than {config.MAX_UPLOAD_BYTES // 1024 // 1024} MB.")
    try:
        return classifier.predict(data, language)
    except InvalidImageError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest) -> Any:
    return await _forward(request, "chatbot", f"{config.CHATBOT_URL}/chat", body.model_dump())


@app.post("/api/crops/recommend")
async def recommend_crops(request: Request, body: CropRequest) -> Any:
    return await _forward(
        request, "crop recommendation", f"{config.CROP_API_URL}/predict/crop", body.model_dump()
    )
