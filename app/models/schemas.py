from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "X-Ray Bone Fracture Detection API"


class FractureRegion(BaseModel):
    x: int = Field(description="X coordinate of the top-left corner")
    y: int = Field(description="Y coordinate of the top-left corner")
    width: int = Field(description="Width of the bounding box")
    height: int = Field(description="Height of the bounding box")
    confidence: float = Field(description="Confidence score (0-1)")
    label: str = Field(description="Classification label")


class AnalysisResult(BaseModel):
    filename: str
    image_size: dict
    fracture_detected: bool
    confidence: float = Field(description="Overall confidence score (0-1)")
    regions: list[FractureRegion] = Field(
        default_factory=list,
        description="Detected fracture regions with bounding boxes",
    )
    summary: str = Field(description="Human-readable summary of the analysis")


class ErrorResponse(BaseModel):
    detail: str
