import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.schemas import AnalysisResult, ErrorResponse
from app.services.bone_detector import bone_detector
from app.utils.image_processing import SUPPORTED_FORMATS

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/xray", tags=["X-Ray Analysis"])

UPLOAD_DIR = Path("uploads")
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


@router.post(
    "/analyze",
    response_model=AnalysisResult,
    responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse}},
    summary="Analyze an X-ray image for bone fractures",
)
async def analyze_xray(file: UploadFile = File(..., description="X-ray image file")):
    if file.content_type not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {file.content_type}. "
            f"Supported formats: {', '.join(SUPPORTED_FORMATS)}",
        )

    file_bytes = await file.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024 * 1024)} MB.",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_ext = Path(file.filename).suffix if file.filename else ".jpg"
    saved_path = UPLOAD_DIR / f"{uuid.uuid4()}{file_ext}"
    saved_path.write_bytes(file_bytes)
    logger.info("Saved uploaded file to %s", saved_path)

    result = await bone_detector.analyze(file_bytes, file.filename or "unknown")
    return result


@router.get(
    "/supported-formats",
    summary="List supported image formats",
)
async def supported_formats():
    return {"formats": sorted(SUPPORTED_FORMATS)}
