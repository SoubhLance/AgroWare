"""Disease classifier: loads the trained model once and predicts from image bytes."""

import io
import json

import torch
from PIL import Image, ImageOps, UnidentifiedImageError

from predict import load_class_names, load_model, predict_image
from predict_with_remedies import CLASS_TO_KB_MAP, get_localized_list, get_localized_value

from . import config
from .schemas import ClassScore, DiseaseResponse, Remedy


class InvalidImageError(ValueError):
    """The upload is not an image this service can read."""


def read_image(data: bytes) -> Image.Image:
    try:
        image = Image.open(io.BytesIO(data))
        if image.width * image.height > config.MAX_IMAGE_PIXELS:
            raise InvalidImageError("Image dimensions are too large.")
        # Phone photos store their rotation in EXIF.
        return ImageOps.exif_transpose(image).convert("RGB")
    except InvalidImageError:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError, SyntaxError) as exc:
        raise InvalidImageError("The file is not a readable image.") from exc


def _score(class_name: str, confidence: float) -> ClassScore:
    crop, _, condition = class_name.partition("_")
    return ClassScore(
        class_name=class_name,
        crop=crop,
        condition=condition.replace("_", " "),
        confidence=round(confidence, 4),
    )


class DiseaseClassifier:
    def __init__(self) -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.class_names = load_class_names(str(config.CLASS_LABELS_PATH))
        self.model = load_model(
            str(config.MODEL_PATH), self.device, len(self.class_names), config.MODEL_ARCH
        )
        self.remedies = json.loads(config.REMEDIES_PATH.read_text(encoding="utf-8"))

    def _remedy(self, class_name: str, language: str) -> Remedy | None:
        entry = self.remedies.get(CLASS_TO_KB_MAP.get(class_name, class_name))
        if entry is None:
            return None
        return Remedy(
            symptoms=get_localized_list(entry.get("symptoms"), language),
            chemical_control=get_localized_list(entry.get("chemical_control"), language),
            organic_remedies=get_localized_list(entry.get("organic_remedies"), language),
            prevention=get_localized_list(entry.get("prevention"), language),
            helpline=get_localized_value(entry.get("emergency_contact"), language),
        )

    def predict(self, data: bytes, language: str = "en") -> DiseaseResponse:
        image = read_image(data)
        class_name, confidence, top3 = predict_image(
            self.model, image, self.class_names, self.device
        )
        return DiseaseResponse(
            prediction=_score(class_name, confidence),
            alternatives=[_score(name, score) for name, score in top3[1:]],
            is_healthy=class_name.endswith("_Healthy"),
            is_uncertain=confidence < config.MIN_CONFIDENCE,
            remedy=self._remedy(class_name, language),
        )
