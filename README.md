# X-Ray Bone Fracture Detection API

A FastAPI-based application that analyzes X-ray images to detect bone fractures. Upload an X-ray image and receive analysis results including fracture detection, confidence scores, and region highlights.

## Features

- Upload X-ray images (JPEG, PNG, BMP, TIFF, DICOM)
- Automated bone fracture detection using CNN-based model
- Heuristic fallback analysis when no trained model is available
- Bounding box regions around detected fractures
- Confidence scoring
- Interactive API documentation (Swagger UI)

## Quick Start

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd ImageProcessing

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`. Visit `http://localhost:8000/docs` for interactive Swagger documentation.

### Running with Docker

```bash
docker compose up --build
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root endpoint with API info |
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/xray/analyze` | Analyze an X-ray image |
| `GET` | `/api/v1/xray/supported-formats` | List supported image formats |

### Example Usage

```bash
curl -X POST "http://localhost:8000/api/v1/xray/analyze" \
  -H "accept: application/json" \
  -F "file=@xray_image.jpg"
```

### Example Response

```json
{
  "filename": "xray_image.jpg",
  "image_size": {"width": 1024, "height": 768},
  "fracture_detected": true,
  "confidence": 0.87,
  "regions": [
    {
      "x": 256,
      "y": 192,
      "width": 512,
      "height": 384,
      "confidence": 0.87,
      "label": "fracture"
    }
  ],
  "summary": "Fracture detected with 87.0% confidence."
}
```

## Using a Trained Model

Place a trained Keras/TensorFlow `.h5` model at `models/fracture_detector.h5`. The model should:

- Accept input shape `(224, 224, 3)` (RGB images normalized to 0-1)
- Output a single sigmoid value (probability of fracture)

Without a trained model, the service uses heuristic edge-detection analysis as a fallback.

## Running Tests

```bash
pytest tests/ -v
```

## Project Structure

```
ImageProcessing/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
│   ├── routers/
│   │   └── xray.py          # X-Ray analysis endpoints
│   ├── services/
│   │   └── bone_detector.py # Fracture detection service
│   └── utils/
│       └── image_processing.py  # Image preprocessing utilities
├── tests/
│   └── test_xray.py         # API tests
├── uploads/                  # Uploaded X-ray images
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── Architecture.md
```

## License

This project is for educational and research purposes.
