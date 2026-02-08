# AI-Driven STL to STEP Converter

A machine learning-powered application for converting STL (Stereolithography) mesh files to STEP (Standard for the Exchange of Product model data) CAD format.

## 📋 Project Overview

This project implements an AI-driven approach to CAD file format conversion, utilizing machine learning models to intelligently map geometric features from STL meshes to STEP CAD entities. The system learns from user corrections and historical data to improve accuracy over time.

## ✅ Requirements Coverage

See `REQUIREMENTS.md` for a full requirement-to-implementation mapping, status, and next steps.

### 🎯 Key Features

- **AI-Powered Schema Inference**: Random Forest classifier for automatic geometric entity detection
- **Learned Correspondence Mapping**: Neural network that learns STL-STEP mappings from training data
- **LLM Integration**: Semantic understanding of geometry using Paderborn University AI API (optional)
- **Smart Validation Engine**: Anomaly detection with learned quality metrics
- **Interactive Mapping Editor**: User interface for reviewing and correcting AI suggestions
- **Learning from Feedback**: System continuously improves from user corrections
- **Export Functionality**: Save learned mappings for reuse

### 👥 Team Members

- **Student A** (Matr. XXXXXXX) - AI/Model Engineering
- **Pauravi Pardeshi** - Backend & APIs
- **Souma Mondal** - UI & Evaluation

**Course**: Data-Driven Engineering (Winter Semester 2025/26)

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 16+ (for frontend)
- pip (Python package manager)
- npm (Node package manager)

### Backend Setup

```bash
# Navigate to backend directory
cd backend/

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p uploads outputs models

# Start the server
python main.py
# or
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend will run at `http://localhost:8000`

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend/

# Install dependencies
npm install

# Start development server
npm start
```

The frontend will run at `http://localhost:3000`

---

## 📁 Project Structure

```
Implementation/
├── backend/
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── schema_inference.py      # ML-based geometric entity detection
│   │   ├── correspondence_learning.py # Neural network correspondence mapper
│   │   ├── llm_assistant.py         # LLM integration for semantic understanding
│   │   └── validation_engine.py     # AI validation with anomaly detection
│   ├── export/
│   │   ├── __init__.py
│   │   └── mapping_exporter.py      # Export mappings in various formats
│   ├── main.py                       # FastAPI application
│   ├── mapping_database.py          # SQLite database for learning
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   │   ├── FileUpload.js
│   │   │   ├── ConversionStatus.js
│   │   │   ├── MappingEditor.js     # Interactive mapping editor
│   │   │   └── ValidationDashboard.js
│   │   ├── App.js
│   │   ├── App.css
│   │   └── index.js
│   ├── package.json
│   └── README.md
├── .gitignore
└── README.md
```

---

## 🔌 API Endpoints

### Core Conversion
- `POST /api/convert` - Convert STL to STEP with AI analysis
- `POST /api/infer-schema` - Infer CAD schema from STL file
- `GET /api/download/{filename}` - Download converted STEP file

### AI & Learning
- `POST /api/suggest-correspondence` - Get AI-powered correspondence suggestions
- `POST /api/feedback` - Submit user corrections for learning
- `POST /api/train` - Train ML models from accumulated data

### Monitoring & Export
- `GET /api/health` - Health check
- `GET /api/metrics` - System metrics and statistics
- `GET /api/export/mappings` - Export learned mappings (JSON/CSV/Rules)

---

## 🤖 AI Components

### 1. Schema Inference Engine
- **Model**: Random Forest Classifier (100 estimators)
- **Input**: Geometric features (vertices, faces, surface area, volume, compactness, symmetry, curvature)
- **Output**: Predicted entity type + confidence score
- **Features**:
  - Automatic feature extraction from mesh data
  - Rule-based fallback when untrained
  - Feature importance tracking
  - Model persistence (pickle format)

### 2. Correspondence Learning
- **Model**: MLP Neural Network (128-64-32 architecture)
- **Input**: STL features + STEP schema characteristics + semantic similarity
- **Output**: Top-K correspondence predictions with confidence scores
- **Features**:
  - Learns from successful historical mappings
  - Online learning from user corrections
  - Graph-based correspondence relationships
  - Rationale generation for predictions

### 3. LLM Assistant
- **Providers**: Paderborn University AI API (OpenAI-compatible), Local fallback
- **Capabilities**:
  - Geometric description generation
  - Correspondence suggestion reasoning
  - Conversion explanation
  - Mock responses when offline
- **Integration**: Optional via API key in `.env`

### 4. Validation Engine
- **Model**: Isolation Forest for anomaly detection
- **Metrics**:
  - Geometric accuracy (point cloud deviation)
  - Topological integrity (Euler characteristic)
  - Surface continuity (edge consistency)
  - Volume preservation (ratio comparison)
  - Learned anomaly detection
- **Adaptive Thresholds**: Learned from successful conversions

---

## 📊 Database Schema

### Mappings Table
Stores STL-STEP correspondences with features, confidence, and success status.

### Feedback Table
Records user corrections for learning and improvement.

### Conversions Table
Historical record of all conversions with validation results.

### Metrics Table
Performance metrics and system statistics.

---

## 🏗️ System Architecture

### Key Components

#### 1. User Interface (Web Frontend)
- **Technology**: React.js
- **Features**:
  - File upload with drag-and-drop support
  - Real-time parameter tuning (accuracy, sensitivity, tolerance, validation mode)
  - Interactive visualization of conversion results (segmentation, topology, metrics)
  - Mapping editor for reviewing and correcting AI suggestions
  - Batch conversion support
- **Communication**: REST API via `fetch()` to backend at `localhost:8000`

#### 2. Backend Service (Python/FastAPI)
- **Technology**: FastAPI with Uvicorn ASGI server
- **Responsibilities**:
  - Orchestrates conversion pipeline (STL parsing → AI analysis → STEP generation)
  - File I/O management (uploads, outputs, temporary storage)
  - Job queueing and background task processing
  - REST API endpoints (15+ endpoints for conversion, analysis, feedback, metrics)
  - Rate limiting (10 requests/min per IP)
- **API**: Exposes standardized REST endpoints for UI and potential external integrations

#### 3. AI Processing Engine
- **Models**:
  - Schema inference (Random Forest classifier, 100 estimators)
  - Correspondence learning (MLP neural network, 128→64→32 architecture)
  - Validation engine (Isolation Forest for anomaly detection)
- **Features**:
  - Mesh segmentation (planar/cylindrical/free-form classification)
  - Feature extraction (11 geometric properties: vertex count, curvature, symmetry, etc.)
  - Surface fitting placeholders (NURBS/B-spline reconstruction)
- **LLM Integration**: University AI-Gateway via Paderborn University AI API for semantic geometric reasoning

#### 4. Geometric Kernel (Placeholder for OpenCascade/PythonOCC)
- **Current State**: Minimal STEP writer with ISO 10303-21 format
- **Responsibilities**:
  - Low-level geometric operations (planned: full integration)
  - B-rep model construction (stub implementation)
  - STEP file generation with valid header/data sections
  - Topology validation (basic edge/face/vertex counting)
- **Future**: Full OpenCascade/PythonOCC integration for production-grade STEP export

#### 5. Validation & QA Module
- **Metrics**:
  - Geometric accuracy (Hausdorff distance, point-to-surface error, accuracy percentage)
  - STL integrity validation (watertightness, normal consistency)
  - STEP syntax validation (token checking, structure compliance)
- **Output**: Detailed quality reports with pass/fail metrics per check
- **Reporting**: JSON reports via `/api/report/{id}` endpoint

#### 6. Data Storage (Temporary)
- **Database**: SQLite (`mappings.db`) for metadata
  - Tables: `mappings`, `feedback`, `conversions`, `metrics`
  - Stores correspondence data, user corrections, conversion history
- **File Storage**: Ephemeral (15-minute TTL)
  - `uploads/` - Input STL files
  - `outputs/` - Generated STEP files
  - Background cleanup task removes files after TTL expires
- **Session Management**: No permanent user sessions; stateless REST API

---

## 🔄 Learning & Improvement Cycle

1. **User uploads STL file** → AI analyzes and suggests correspondence
2. **System suggests mappings** with confidence scores
3. **User reviews and corrects** suggestions in mapping editor
4. **Feedback is recorded** in database with user_verified=true
5. **System retrains models** using accumulated verified data
6. **Accuracy improves** over time with more training examples

---

## 📈 Training the System

### Collect Training Data

```bash
# Add sample mappings to database
python -c "
from mapping_database import MappingDatabase

db = MappingDatabase()

# Example: Add a CYLINDER mapping
db.add_mapping(
    stl_entity_type='CYLINDER',
    step_entity_type='CYLINDRICAL_SURFACE',
    stl_features={
        'vertex_count': 1000,
        'face_count': 500,
        'surface_area': 1500,
        'volume': 500,
        'compactness': 0.75,
        'symmetry_score': 0.9
    },
    step_schema={'name': 'CYLINDRICAL_SURFACE'},
    confidence=0.9,
    success=True,
    user_verified=True
)

print('Training data added')
"
```

### Train Models

```bash
curl -X POST http://localhost:8000/api/train \
  -H "Content-Type: application/json" \
  -d '{"force_retrain": true}'
```

### Export Learned Mappings

```bash
# JSON format
curl http://localhost:8000/api/export/mappings?format=json > mappings.json

# CSV format
curl http://localhost:8000/api/export/mappings?format=csv > mappings.csv

# Rules format
curl http://localhost:8000/api/export/mappings?format=rules > rules.json
```

---

## 🔧 Configuration

### Environment Variables

Create `backend/.env` from `.env.example`:

```bash
cp backend/.env.example backend/.env
```

Edit `.env` to add:
- **Paderborn University AI API Key** (optional): `PADERBORN_AI_API_KEY`
- **Database Path**: `DATABASE_URL`
- **Server Settings**: `SERVER_PORT`, `SERVER_HOST`

---

## 📝 Usage Examples

### Convert STL to STEP

```bash
curl -X POST http://localhost:8000/api/convert \
  -F "file=@model.stl" \
  -F "validation_mode=standard"
```

Response:
```json
{
  "success": true,
  "conversion_id": 1,
  "entity_detected": "CYLINDER",
  "confidence": 0.85,
  "correspondences": [...],
  "validation": {...},
  "download_url": "/api/download/model.stl.step"
}
```

### Get Metrics

```bash
curl http://localhost:8000/api/metrics
```

### Submit Feedback

```bash
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "mapping_id": 1,
    "correct_step_type": "CYLINDRICAL_SURFACE",
    "user_id": "user123"
  }'
```

---

## 🧪 Testing

### Test Backend Health

```bash
curl http://localhost:8000/
```

### Test Frontend Connection

The frontend automatically proxies API calls to `http://localhost:8000` via the proxy setting in `package.json`.

---

## 🚀 Deployment

### Local Development

```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Frontend
cd frontend
npm start
```

### Production Deployment (Railway/Render)

1. Build React frontend:
   ```bash
   cd frontend
   npm run build
   ```

2. Copy build to backend:
   ```bash
   cp -r frontend/build backend/static
   ```

3. Deploy backend with Procfile:
   ```
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

---

## 📊 Performance Metrics

Monitor system performance:

```bash
# Check success rate
curl http://localhost:8000/api/metrics
```

Expected metrics:
- **Success Rate**: Percentage of successful conversions
- **Popular Mappings**: Most frequently used correspondences
- **AI Status**: Training status of each model

---

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.9+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check port availability
lsof -i :8000  # Kill if needed: kill -9 <PID>
```

### Frontend can't connect to backend
```bash
# Ensure backend is running on 8000
curl http://localhost:8000/

# Check proxy in package.json
cat frontend/package.json | grep proxy

# Clear Node cache if needed
rm -rf frontend/node_modules package-lock.json
npm install
```

### Database locked
```bash
# Remove and reinit database
rm mappings.db
python -c "from mapping_database import MappingDatabase; MappingDatabase()"
```

---

## 📚 Documentation

- **Backend**: See `backend/README.md`
- **Frontend**: See `frontend/README.md`
- **API**: See API Endpoints section above
- **AI Models**: See AI Components section above

---

## 📄 License

Group 16 Project - Data-Driven Engineering Course
Winter Semester 2025/26

---

## 📞 Contact

For questions or issues:
- **Student A** (AI/Model Engineering)
- **Pauravi Pardeshi** (Backend)
- **Souma Mondal** (UI/Evaluation)

---

## 🔮 Future Improvements

- [ ] Pre-trained PointNet++/DGCNN models for feature extraction
- [ ] NURBS surface fitting with geomdl
- [ ] OpenCASCADE integration for STEP export
- [ ] Visualization of 3D meshes with Three.js
- [ ] Advanced validation with semantic checks
- [ ] Real-time model training pipeline
- [ ] Batch processing for multiple files
- [ ] Web-based model training dashboard

---

**Last Updated**: February 7, 2026
