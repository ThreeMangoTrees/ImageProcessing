import io

import cv2
import numpy as np
from PIL import Image

SUPPORTED_FORMATS = {"image/jpeg", "image/png", "image/dicom", "image/bmp", "image/tiff"}
TARGET_SIZE = (224, 224)


def validate_image(content_type: str) -> bool:
    return content_type in SUPPORTED_FORMATS


def load_image(file_bytes: bytes) -> np.ndarray:
    image = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    return np.array(image)


def preprocess_for_model(image: np.ndarray) -> np.ndarray:
    resized = cv2.resize(image, TARGET_SIZE)
    normalized = resized.astype(np.float32) / 255.0
    return np.expand_dims(normalized, axis=0)


def apply_clahe(image: np.ndarray) -> np.ndarray:
    """Apply Contrast Limited Adaptive Histogram Equalization for better X-ray visibility."""
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2RGB)
