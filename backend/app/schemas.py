"""Request and response models."""

from typing import Literal

from pydantic import BaseModel, Field

Language = Literal["en", "hi", "pa"]


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    model_loaded: bool


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    language: Literal["en", "hi", "pa", "hinglish"] | None = None


class ChatResponse(BaseModel):
    reply: str
    detected_language: str
    matched_intent: str | None = None
    confidence: float | None = None


class CropRequest(BaseModel):
    location: str = Field(min_length=2, max_length=100)
    month: int = Field(ge=1, le=12)


class ClassScore(BaseModel):
    class_name: str
    crop: str
    condition: str
    confidence: float


class Remedy(BaseModel):
    symptoms: list[str]
    chemical_control: list[str]
    organic_remedies: list[str]
    prevention: list[str]
    helpline: str


class DiseaseResponse(BaseModel):
    prediction: ClassScore
    alternatives: list[ClassScore]
    is_healthy: bool
    is_uncertain: bool
    # None when the class has no entry in the remedies file.
    remedy: Remedy | None
