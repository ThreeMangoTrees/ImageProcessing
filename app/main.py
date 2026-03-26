import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import xray

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

app = FastAPI(
    title="X-Ray Bone Fracture Detection API",
    description=(
        "An API for analyzing X-ray images to detect bone fractures. "
        "Upload an X-ray image and receive analysis results including "
        "fracture detection, confidence scores, and region highlights."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(xray.router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": "X-Ray Bone Fracture Detection API"}


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "X-Ray Bone Fracture Detection API",
        "docs": "/docs",
        "health": "/health",
    }
