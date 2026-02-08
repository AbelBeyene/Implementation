# Backend Startup Guide

## Prerequisites Installed ✅
All dependencies have been installed in the virtual environment:
- fastapi, uvicorn, pydantic
- numpy, scikit-learn, scipy, pandas
- python-multipart, aiofiles, python-dotenv
- Logging configured to write to `conversion.log`

## Quick Start

### 1. Open a Terminal in the Backend Directory

```bash
cd path/to/Implementation/backend
```

### 2. Activate Virtual Environment

```bash
source venv/bin/activate
```

(On Windows: `venv\Scripts\activate`)

### 3. Start the Backend Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
2026-02-07 19:20:10,383 - main - INFO - AI STL to STEP Converter started
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### 4. Test the Backend (in a new terminal)

```bash
# Health check
curl http://localhost:8000/api/health

# Should return:
# {"status": "healthy", "timestamp": "2026-02-07T19:20:30.123456", "database": "connected"}

# Root endpoint
curl http://localhost:8000/

# Should return service status and AI component status
```

### 5. Access API Documentation

Open http://localhost:8000/docs in your browser for interactive Swagger UI.

---

## What's Running

✅ **Backend API Server** (port 8000)
- 15+ endpoints for STL conversion, validation, batch processing
- Logging to `conversion.log` + console
- Rate limiting (10 req/min per IP)
- SQLite database (auto-created)

---

## Frontend (Separate Terminal)

Once backend is running, start frontend:

```bash
cd path/to/Implementation/frontend
npm install  # If not already done
npm start
```

Frontend will open at **http://localhost:3000**

---

## Troubleshooting

### Port 8000 Already in Use
```bash
# Kill the process using port 8000
pkill -f "uvicorn"
lsof -i :8000  # Check what's using it
```

### Missing Dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Paderborn AI Library Warning (Non-critical)
```
Paderborn AI library not available. Using mock responses.
```
This appears if the optional `openai` library isn't installed. The system works without it using mock responses for LLM features.

---

## Key Endpoints

**Conversion:**
- `POST /api/convert` – Convert single STL file
- `POST /api/batch-convert` – Convert multiple files

**Analysis:**
- `POST /api/infer-schema` – Analyze STL structure
- `POST /api/suggest-correspondence` – Get mapping suggestions

**Reports:**
- `GET /api/report/{id}` – Get conversion report
- `GET /api/metrics` – System metrics

**Utilities:**
- `GET /api/health` – Health check
- `GET /docs` – Swagger UI
- `GET /redoc` – ReDoc documentation

---

## Next Steps

1. **Start Backend** (this guide)
2. **Start Frontend** (http://localhost:3000)
3. **Upload STL File** and test conversion pipeline
4. **Collect Training Data** (20-30 STL-STEP pairs) for model improvement

---

**Status**: ✅ Ready to run  
**Last Updated**: February 7, 2026
