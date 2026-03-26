# Architecture

## Overview

The X-Ray Bone Fracture Detection API follows a layered architecture pattern, separating concerns across distinct layers: routing, business logic, and utilities.

## System Architecture

```
┌─────────────────────────────────────────────┐
│                  Client                      │
│          (Browser / curl / App)              │
└──────────────────┬──────────────────────────┘
                   │ HTTP (REST)
┌──────────────────▼──────────────────────────┐
│              FastAPI Server                  │
│         (uvicorn ASGI server)                │
├─────────────────────────────────────────────┤
│  Middleware Layer                            │
│  ├── CORS Middleware                         │
│  └── Request/Response Logging               │
├─────────────────────────────────────────────┤
│  Router Layer (app/routers/)                 │
│  ├── GET  /health                           │
│  ├── GET  /                                 │
│  ├── POST /api/v1/xray/analyze              │
│  └── GET  /api/v1/xray/supported-formats    │
├─────────────────────────────────────────────┤
│  Service Layer (app/services/)               │
│  └── BoneDetectorService                    │
│      ├── ML Model Prediction (TensorFlow)   │
│      └── Heuristic Fallback (Edge Detection)│
├─────────────────────────────────────────────┤
│  Utility Layer (app/utils/)                  │
│  └── Image Processing                       │
│      ├── Image Loading (Pillow)             │
│      ├── Preprocessing (OpenCV)             │
│      └── CLAHE Enhancement                  │
├─────────────────────────────────────────────┤
│  Data Layer                                  │
│  ├── File System (uploads/)                 │
│  └── Model Storage (models/)                │
└─────────────────────────────────────────────┘
```

## Component Details

### 1. Router Layer (`app/routers/xray.py`)

Handles HTTP request routing, input validation, and response serialization. Validates uploaded file format and size before passing to the service layer.

- **Input validation**: Content type checking, file size limits (20 MB)
- **File persistence**: Saves uploaded images to `uploads/` with UUID filenames
- **Error handling**: Returns structured error responses for invalid inputs

### 2. Service Layer (`app/services/bone_detector.py`)

Contains the core business logic for fracture detection. Implements a dual-mode detection strategy:

- **ML Mode**: Uses a pre-trained TensorFlow/Keras CNN model (`models/fracture_detector.h5`) for classification. The model expects 224x224 RGB images and outputs a sigmoid probability.
- **Heuristic Mode**: Falls back to image processing techniques (Sobel edge detection, CLAHE enhancement) when no trained model is available. Analyzes edge density to flag potential fractures.

### 3. Utility Layer (`app/utils/image_processing.py`)

Provides image manipulation functions shared across the application:

- **Image loading**: Converts uploaded bytes to NumPy arrays via Pillow
- **Preprocessing**: Resizes, normalizes, and batches images for model input
- **CLAHE**: Enhances X-ray contrast for better feature extraction

### 4. Data Models (`app/models/schemas.py`)

Pydantic models defining the API contract:

- `AnalysisResult`: Response schema with fracture detection results
- `FractureRegion`: Bounding box and confidence for detected regions
- `HealthResponse`, `ErrorResponse`: Standard response schemas

## Request Flow

```
1. Client uploads X-ray image via POST /api/v1/xray/analyze
2. Router validates file format and size
3. Image is saved to uploads/ directory
4. BoneDetectorService receives raw image bytes
5. Image is loaded, enhanced (CLAHE), and preprocessed (resize, normalize)
6. If trained model exists → CNN prediction
   Else → Heuristic edge-detection analysis
7. Results are packaged into AnalysisResult schema
8. JSON response returned to client
```

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Web Framework | FastAPI |
| ASGI Server | Uvicorn |
| ML Framework | TensorFlow/Keras |
| Image Processing | OpenCV, Pillow |
| Validation | Pydantic |
| Containerization | Docker |

## Deployment

The application is containerized with Docker and can be deployed via `docker compose up`. The container exposes port 8000 and uses a multi-stage build to minimize image size.
