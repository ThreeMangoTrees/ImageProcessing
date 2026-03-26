import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def _create_test_image(fmt: str = "JPEG") -> bytes:
    img = Image.new("RGB", (224, 224), color=(128, 128, 128))
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    buf.seek(0)
    return buf.read()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "docs" in data


def test_analyze_xray_jpeg():
    image_bytes = _create_test_image("JPEG")
    response = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("test.jpg", image_bytes, "image/jpeg")},
    )
    assert response.status_code == 200
    data = response.json()
    assert "fracture_detected" in data
    assert "confidence" in data
    assert "summary" in data
    assert data["filename"] == "test.jpg"


def test_analyze_xray_png():
    image_bytes = _create_test_image("PNG")
    response = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("test.png", image_bytes, "image/png")},
    )
    assert response.status_code == 200


def test_analyze_unsupported_format():
    response = client.post(
        "/api/v1/xray/analyze",
        files={"file": ("test.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 400
    assert "Unsupported file format" in response.json()["detail"]


def test_supported_formats():
    response = client.get("/api/v1/xray/supported-formats")
    assert response.status_code == 200
    data = response.json()
    assert "formats" in data
    assert "image/jpeg" in data["formats"]
