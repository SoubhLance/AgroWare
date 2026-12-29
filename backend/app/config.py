"""Settings, all read from environment variables."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _path(name: str, default: str) -> Path:
    path = Path(os.getenv(name) or default)
    return path if path.is_absolute() else BASE_DIR / path


MODEL_PATH = _path("MODEL_PATH", "weights/efficientnetb0_best_final.pt")
MODEL_ARCH = os.getenv("MODEL_ARCH") or "efficientnetb0"
CLASS_LABELS_PATH = _path("CLASS_LABELS_PATH", "data_output/class_labels.json")
REMEDIES_PATH = _path("REMEDIES_PATH", "disease_remedies_in.json")

# Below this confidence the result is reported as uncertain.
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE") or 0.6)
MAX_UPLOAD_BYTES = int(float(os.getenv("MAX_UPLOAD_MB") or 10) * 1024 * 1024)
MAX_IMAGE_PIXELS = 50_000_000

CHATBOT_URL = (os.getenv("CHATBOT_URL") or "http://localhost:8001").rstrip("/")
CROP_API_URL = (os.getenv("CROP_API_URL") or "https://crop-pred-5dtn.onrender.com").rstrip("/")
# Free Render services can take about a minute to wake up.
UPSTREAM_TIMEOUT = float(os.getenv("UPSTREAM_TIMEOUT") or 75)

CORS_ORIGINS = [
    origin.strip()
    for origin in (os.getenv("CORS_ORIGINS") or "http://localhost:8080").split(",")
    if origin.strip()
]
