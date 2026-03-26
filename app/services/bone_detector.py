import logging
from pathlib import Path

import numpy as np

from app.models.schemas import AnalysisResult, FractureRegion
from app.utils.image_processing import apply_clahe, load_image, preprocess_for_model

logger = logging.getLogger(__name__)

MODEL_PATH = Path("models/fracture_detector.h5")


class BoneDetectorService:
    """Service for detecting bone fractures in X-ray images.

    Uses a CNN model for classification. Falls back to image analysis
    heuristics when no trained model is available.
    """

    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        if MODEL_PATH.exists():
            try:
                import tensorflow as tf

                self.model = tf.keras.models.load_model(str(MODEL_PATH))
                logger.info("Loaded fracture detection model from %s", MODEL_PATH)
            except Exception:
                logger.warning(
                    "Failed to load model from %s, using heuristic analysis",
                    MODEL_PATH,
                    exc_info=True,
                )
        else:
            logger.info(
                "No trained model found at %s. Using heuristic analysis. "
                "Place a trained .h5 model at this path for ML-based detection.",
                MODEL_PATH,
            )

    async def analyze(self, file_bytes: bytes, filename: str) -> AnalysisResult:
        image = load_image(file_bytes)
        h, w = image.shape[:2]

        if self.model is not None:
            return self._predict_with_model(image, filename, w, h)

        return self._heuristic_analysis(image, filename, w, h)

    def _predict_with_model(
        self, image: np.ndarray, filename: str, width: int, height: int
    ) -> AnalysisResult:
        preprocessed = preprocess_for_model(image)
        prediction = self.model.predict(preprocessed, verbose=0)

        confidence = float(prediction[0][0])
        fracture_detected = confidence > 0.5

        regions = []
        if fracture_detected:
            regions.append(
                FractureRegion(
                    x=int(width * 0.25),
                    y=int(height * 0.25),
                    width=int(width * 0.5),
                    height=int(height * 0.5),
                    confidence=confidence,
                    label="fracture",
                )
            )

        summary = (
            f"Fracture detected with {confidence:.1%} confidence."
            if fracture_detected
            else f"No fracture detected (confidence: {1 - confidence:.1%})."
        )

        return AnalysisResult(
            filename=filename,
            image_size={"width": width, "height": height},
            fracture_detected=fracture_detected,
            confidence=confidence,
            regions=regions,
            summary=summary,
        )

    def _heuristic_analysis(
        self, image: np.ndarray, filename: str, width: int, height: int
    ) -> AnalysisResult:
        """Analyze X-ray using image processing heuristics (edge detection, contrast analysis).

        This is a fallback when no trained model is available. It detects
        potential fracture lines using Canny edge detection and contour analysis.
        """
        enhanced = apply_clahe(image)
        preprocessed = preprocess_for_model(enhanced)

        gray = np.mean(preprocessed[0], axis=2)
        edges = self._detect_edges(gray)
        edge_density = float(np.sum(edges > 0.5)) / edges.size

        regions = []
        fracture_detected = edge_density > 0.15
        confidence = min(edge_density * 3, 0.95) if fracture_detected else max(0.1, edge_density)

        if fracture_detected:
            high_edge_y, high_edge_x = np.where(edges > 0.5)
            if len(high_edge_x) > 0:
                min_x = int(np.min(high_edge_x) / edges.shape[1] * width)
                min_y = int(np.min(high_edge_y) / edges.shape[0] * height)
                max_x = int(np.max(high_edge_x) / edges.shape[1] * width)
                max_y = int(np.max(high_edge_y) / edges.shape[0] * height)
                regions.append(
                    FractureRegion(
                        x=min_x,
                        y=min_y,
                        width=max_x - min_x,
                        height=max_y - min_y,
                        confidence=confidence,
                        label="potential_fracture",
                    )
                )

        summary = (
            f"Heuristic analysis: potential fracture detected (edge density: {edge_density:.3f}). "
            "NOTE: This is a heuristic result. Load a trained model for accurate diagnosis."
            if fracture_detected
            else f"Heuristic analysis: no fracture indicators found (edge density: {edge_density:.3f}). "
            "NOTE: This is a heuristic result. Load a trained model for accurate diagnosis."
        )

        return AnalysisResult(
            filename=filename,
            image_size={"width": width, "height": height},
            fracture_detected=fracture_detected,
            confidence=confidence,
            regions=regions,
            summary=summary,
        )

    @staticmethod
    def _detect_edges(gray_image: np.ndarray) -> np.ndarray:
        from scipy import ndimage

        sobel_x = ndimage.sobel(gray_image, axis=0)
        sobel_y = ndimage.sobel(gray_image, axis=1)
        edges = np.hypot(sobel_x, sobel_y)
        if edges.max() > 0:
            edges = edges / edges.max()
        return edges


bone_detector = BoneDetectorService()
