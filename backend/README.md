# Backend Documentation

## 📋 Overview

FastAPI-based backend server for AI-driven STL to STEP conversion with machine learning models for intelligent geometric mapping.

## 🏗️ Architecture

### Main Components

1. **FastAPI Application** (`main.py`)
   - REST API endpoints for conversion and learning
   - CORS middleware for frontend integration
   - Static file serving for React frontend
   - Background task handling

2. **AI Models** (`ai/`)
   - `schema_inference.py`: Random Forest for entity detection
   - `correspondence_learning.py`: MLP Neural Network for mapping
   - `llm_assistant.py`: LLM integration (optional)
   - `validation_engine.py`: Anomaly detection and validation

3. **Data Management** 
   - `mapping_database.py`: SQLite database with learning capability
   - `export/mapping_exporter.py`: Export learned mappings

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- pip (Python package manager)

### Installation

```bash
# Navigate to backend
cd backend/

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p uploads outputs models

# Copy environment template
cp .env.example .env
```

### Running the Server

```bash
# Development mode (with auto-reload)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Server will be available at `http://localhost:8000`

## 📡 API Endpoints

### Health & Status

```http
GET /
```
Returns service status and AI component training status.

```http
GET /api/health
```
Quick health check endpoint.

### Conversion

```http
POST /api/convert
Content-Type: multipart/form-data

- file: STL file (required)
- validation_mode: 'strict', 'standard', 'lenient' (default: 'standard')
```

Converts STL to STEP with AI analysis.

Response:
```json
{
  "success": true,
  "conversion_id": 1,
  "entity_detected": "CYLINDER",
  "confidence": 0.85,
  "correspondences": [
    {
      "correspondence": "CYLINDER->CYLINDRICAL_SURFACE",
      "confidence": 0.85,
      "rationale": "..."
    }
  ],
  "validation": {
    "overall_passed": true,
    "pass_rate": 0.8,
    "average_confidence": 0.82,
    "total_checks": 5,
    "failed_checks": []
  },
  "duration_seconds": 2.3,
  "download_url": "/api/download/file.stl.step"
}
```

### Schema Inference

```http
POST /api/infer-schema
Content-Type: multipart/form-data

- file: STL file (required)
```

Analyzes geometry and suggests entity types.

### Correspondence Suggestions

```http
POST /api/suggest-correspondence
Content-Type: application/json

{
  "stl_entity": {
    "type": "CYLINDER",
    "features": {...}
  },
  "step_schemas": [...]
}
```

Gets AI suggestions from multiple sources (ML, LLM, Graph).

### User Feedback

```http
POST /api/feedback
Content-Type: application/json

{
  "mapping_id": 1,
  "correct_step_type": "CYLINDRICAL_SURFACE",
  "user_id": "user123"
}
```

Records user corrections for learning.

### Model Training

```http
POST /api/train
Content-Type: application/json

{
  "force_retrain": false
}
```

Trains ML models from accumulated verified data.

Requires at least 10 verified training samples.

### Metrics & Analytics

```http
GET /api/metrics
```

Returns success rates and popular mappings.

### Export Mappings

```http
GET /api/export/mappings?format=json|csv|rules
```

Exports learned mappings in specified format.

### Download Converted File

```http
GET /api/download/{filename}
```

Downloads the converted STEP file.

## 🤖 AI Components

### 1. Schema Inference Engine

**File**: `ai/schema_inference.py`

**Purpose**: Automatically detect geometric entity types from STL meshes

**Model**: Random Forest Classifier (100 estimators)

**Features Extracted**:
- Vertex count, face count, edge count
- Surface area, volume
- Bounding box aspect ratio
- Compactness (sphere=1.0)
- Symmetry score
- Curvature statistics (mean, std, min, max)
- Topological hash

**Entity Types**:
```
'CYLINDER', 'SPHERE', 'CONE', 'TORUS', 'BOX',
'PLANE', 'CURVED_SURFACE', 'FREEFORM'
```

**Usage**:
```python
from ai.schema_inference import SchemaInferenceEngine

engine = SchemaInferenceEngine()

# Extract features
features = engine.extract_features(stl_data)

# Predict entity type
entity_type, confidence, details = engine.predict(stl_data)

# Train on labeled data
training_results = engine.train(training_data)

# Save/load model
engine.save_model('models/schema_inference.pkl')
engine.load_model('models/schema_inference.pkl')
```

### 2. Correspondence Learning

**File**: `ai/correspondence_learning.py`

**Purpose**: Learn mappings between STL entities and STEP representations

**Model**: MLP Neural Network (128-64-32 architecture)

**Features**:
- STL geometric features (6 features)
- STEP schema properties (4 features)
- Semantic similarity (1 feature)

**Usage**:
```python
from ai.correspondence_learning import CorrespondenceMapper

mapper = CorrespondenceMapper()

# Train on historical correspondences
training_data = [
  {
    'stl_features': {...},
    'step_schema': {...},
    'correspondence': 'CYLINDER->CYLINDRICAL_SURFACE',
    'user_verified': True
  }
]
results = mapper.train(training_data)

# Get predictions
suggestions = mapper.predict_correspondence(
  stl_features,
  step_schema,
  top_k=3
)

# Learn from user corrections
mapper.update_from_feedback(
  stl_features,
  step_schema,
  'CYLINDRICAL_SURFACE',  # Correct type
  'PLANAR_SURFACE'  # Predicted type
)
```

### 3. LLM Assistant (Optional)

**File**: `ai/llm_assistant.py`

**Providers**: Paderborn University AI (OpenAI-compatible), Anthropic, Local

**Capabilities**:
- Geometric description generation
- Correspondence reasoning
- Conversion explanations
- Fallback to mock responses when offline

**Usage**:
```python
from ai.llm_assistant import LLMAssistant, LLMConfig
import os

config = LLMConfig(
  provider='openai',  # Paderborn University AI (OpenAI-compatible)
  model='gpt-4',
  api_key=os.getenv('PADERBORN_AI_API_KEY'),
  temperature=0.7
)

assistant = LLMAssistant(config)

# Describe geometry
description = await assistant.describe_geometry(
  geometric_features,
  context="STL file: model.stl"
)

# Get correspondence suggestions
suggestions = await assistant.suggest_correspondence(
  stl_entity,
  step_schemas,
  historical_mappings
)
```

### 4. Validation Engine

**File**: `ai/validation_engine.py`

**Purpose**: Validate conversion quality with learned metrics

**Model**: Isolation Forest for anomaly detection

**Validation Checks**:
1. **Geometric Accuracy**: Deviation between STL and STEP
2. **Topological Integrity**: Euler characteristic preservation
3. **Surface Continuity**: Edge consistency
4. **Volume Preservation**: Volume ratio comparison
5. **Anomaly Detection**: ML-based outlier detection

**Usage**:
```python
from ai.validation_engine import ValidationEngine

engine = ValidationEngine()

# Train from successful conversions
successful_conversions = [...]
engine.train_from_successful_conversions(successful_conversions)

# Validate conversion
validation_results = engine.validate_conversion(
  {
    'stl_data': stl_data,
    'step_data': step_data
  },
  strict_mode=False
)

# Get summary
summary = engine.get_validation_summary(validation_results)
```

## 📊 Database

**File**: `mapping_database.py`

**Database**: SQLite (mappings.db)

**Tables**:
1. **mappings**: STL-STEP correspondences
2. **feedback**: User corrections
3. **conversions**: Conversion history
4. **metrics**: Performance metrics

**Usage**:
```python
from mapping_database import MappingDatabase

db = MappingDatabase()

# Add mapping
mapping_id = db.add_mapping(
  stl_entity_type='CYLINDER',
  step_entity_type='CYLINDRICAL_SURFACE',
  stl_features={...},
  step_schema={...},
  confidence=0.9,
  success=True,
  user_verified=True
)

# Get training data
training_data = db.get_training_data(
  verified_only=True,
  min_confidence=0.7
)

# Get success rate
stats = db.get_success_rate(stl_entity_type='CYLINDER', days=30)

# Export mappings
json_export = db.export_mappings(format='json')

db.close()
```

## 📤 Export System

**File**: `export/mapping_exporter.py`

Exports learned mappings in multiple formats.

**Supported Formats**:
- **JSON**: Full mapping data with features and schema
- **CSV**: Simplified tabular format
- **Rules**: Rule definitions for inference engine

**Usage**:
```python
from export.mapping_exporter import MappingExporter

exporter = MappingExporter(mapping_db)

# Export as JSON
json_data = exporter.export_to_json(include_metadata=True)

# Export as CSV
csv_data = exporter.export_to_csv()

# Export as rules
rules = exporter.export_mapping_rules()
```

## ⚙️ Configuration

### Environment Variables (`.env`)

```env
# Paderborn University AI API Key (OpenAI-compatible)
PADERBORN_AI_API_KEY=your-key-here

# Database
DATABASE_URL=sqlite:///mappings.db

# Server
SERVER_PORT=8000
SERVER_HOST=0.0.0.0
```

### Application Settings

Edit `main.py` to modify:
- Model paths
- Validation thresholds
- Training parameters
- Default configurations

## 🧪 Testing

### Test API Health

```bash
curl http://localhost:8000/
```

### Test Conversion

```bash
curl -X POST http://localhost:8000/api/convert \
  -F "file=@test_model.stl" \
  -F "validation_mode=standard"
```

### Test Training

```bash
curl -X POST http://localhost:8000/api/train \
  -H "Content-Type: application/json" \
  -d '{"force_retrain": true}'
```

## 📈 Performance Optimization

### Memory Usage
- Models are loaded once at startup
- Database connection is persistent
- File uploads are streamed

### Speed
- Features are extracted on-the-fly
- ML predictions use cached scalers
- Validation checks are parallelizable

### Scalability
- Use multiple Uvicorn workers in production
- Consider model caching layer for repeated files
- Implement async file processing

## 🔒 Security Considerations

1. **File Upload**:
   - Validates file extension (.stl)
   - Limits file size (50MB)
   - Stores uploads in separate directory
   - Generates unique filenames

2. **API Security**:
   - CORS enabled for frontend
   - No sensitive data in responses
   - Database access controlled

3. **Environment Variables**:
   - Never commit `.env` file
   - Use `.env.example` as template
   - Rotate API keys regularly

## 🐛 Debugging

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check database contents:

```bash
sqlite3 mappings.db
sqlite> SELECT * FROM mappings LIMIT 5;
sqlite> SELECT COUNT(*) FROM mappings WHERE success = TRUE;
```

## 📚 Dependencies

See `requirements.txt` for full list:

- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **pydantic**: Data validation
- **numpy**: Numerical computing
- **scikit-learn**: Machine learning
- **scipy**: Scientific computing
- **pandas**: Data analysis (optional)
- **openai**: Paderborn University AI API client library (optional, OpenAI-compatible)

## 🚀 Deployment

### Local Development
See Quick Start section above.

### Production Deployment

1. Install production dependencies:
   ```bash
   pip install gunicorn
   ```

2. Run with Gunicorn:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 main:app
   ```

3. Use reverse proxy (nginx):
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
       }
   }
   ```

## 📞 Support

For issues or questions about the backend:
- Check logs: `tail -f *.log`
- Review API responses
- Test endpoints individually
- Clear database and retrain if needed

---

**Last Updated**: February 7, 2026
