# 🚀 QUICKSTART GUIDE

Complete step-by-step instructions to get the AI-Driven STL to STEP Converter running.

## Prerequisites

Before starting, ensure you have:
- **Python 3.9+** (check with `python3 --version`)
- **Node.js 16+** (check with `node --version`)
- **npm 7+** (check with `npm --version`)
- **Git** (optional, for version control)
- **~2 GB** free disk space
- **5-10 minutes** to complete setup

## Option 1: Automated Setup (Recommended)

### On Linux/Mac:

```bash
# Navigate to the project root
cd /path/to/Implementation

# Make setup script executable
chmod +x setup.sh

# Run automated setup
./setup.sh

# Then to start both servers:
chmod +x start.sh
./start.sh
```

### On Windows (PowerShell):

```powershell
# Navigate to project root
cd C:\path\to\Implementation

# Run setup (may need to adjust execution policy)
python setup_windows.py
```

## Option 2: Manual Setup

### Step 1: Backend Setup (Terminal 1)

```bash
# Navigate to backend
cd backend/

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
mkdir -p uploads outputs models

# Copy environment template
cp .env.example .env

# Test the installation
python3 -c "import fastapi; import sklearn; print('✓ All dependencies installed')"

# Start the backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Step 2: Frontend Setup (Terminal 2)

```bash
# Navigate to frontend (in a NEW terminal)
cd frontend/

# Install dependencies
npm install

# Start the development server
npm start
```

**Expected Output:**
```
Compiled successfully!
Local:            http://localhost:3000
```

### Step 3: Access the Application

Open your web browser and navigate to:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs (interactive Swagger UI)

## Verify Installation

### Test Backend

In a new terminal, run:

```bash
# Check backend health
curl http://localhost:8000/

# Expected response:
# {"service":"AI-Driven STL to STEP Converter","version":"1.0.0","status":"operational",...}
```

### Test Frontend

Check that:
- Frontend loads at http://localhost:3000 ✓
- Upload section is visible ✓
- Tabs are clickable ✓

### Test API Connection

1. Go to http://localhost:3000 in your browser
2. Should not see any connection errors in browser console (F12 → Console)
3. Try uploading a test file (creates sample data)

## Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'fastapi'"

**Solution:**
```bash
cd backend/
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: "npm: command not found"

**Solution:**
- Install Node.js from https://nodejs.org/
- Verify installation: `node --version && npm --version`
- Close and reopen terminal

### Issue: Port 8000 or 3000 already in use

**Solution:**

For port 8000:
```bash
# Linux/Mac - Find and kill process
lsof -i :8000
kill -9 <PID>

# Or change port:
uvicorn main:app --reload --port 8001
```

For port 3000:
```bash
# Linux/Mac - Find and kill process
lsof -i :3000
kill -9 <PID>

# Or change port in package.json proxy setting
```

### Issue: "venv: command not found"

**Solution:**
```bash
# Use python3 explicitly
python3 -m venv venv

# Or install venv:
# Ubuntu/Debian:
sudo apt-get install python3-venv

# Mac (with Homebrew):
brew install python3
```

### Issue: Frontend shows blank page

**Solution:**
1. Check browser console (F12) for errors
2. Ensure backend is running on http://localhost:8000
3. Check network tab - API calls should go to `/api/...`
4. Clear browser cache: Ctrl+Shift+Delete
5. Hard refresh: Ctrl+Shift+R

### Issue: "sqlite3.OperationalError: database is locked"

**Solution:**
```bash
# Remove and reinitialize database
rm mappings.db

# Restart backend - database will be recreated automatically
```

## Directory Structure After Setup

```
Implementation/
├── backend/
│   ├── venv/                    # Virtual environment (after setup)
│   ├── ai/
│   │   ├── schema_inference.py
│   │   ├── correspondence_learning.py
│   │   ├── llm_assistant.py
│   │   └── validation_engine.py
│   ├── export/
│   │   └── mapping_exporter.py
│   ├── uploads/                 # User uploads (after first conversion)
│   ├── outputs/                 # Converted files (after first conversion)
│   ├── models/                  # Trained models (after training)
│   ├── main.py
│   ├── mapping_database.py
│   ├── requirements.txt
│   ├── mappings.db              # Database (created automatically)
│   └── README.md
├── frontend/
│   ├── node_modules/            # Dependencies (after npm install)
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   ├── App.js
│   │   └── index.js
│   ├── package.json
│   ├── build/                   # Build output (after npm run build)
│   └── README.md
├── README.md
├── setup.sh                      # Automated setup
└── .gitignore
```

## First Time Usage

### 1. Convert Your First File

1. Go to http://localhost:3000
2. Click "Upload & Convert" tab
3. Drag-and-drop an STL file (or click to browse)
4. Click "Convert to STEP" button
5. Wait for conversion (takes 2-5 seconds)
6. See results in "Results" tab

### 2. Review AI Suggestions

1. Click "Mapping Editor" tab
2. See the AI-suggested correspondences
3. Adjust confidence slider if needed
4. Click "Save Mapping & Learn"

### 3. Check Validation

1. Click "Validation" tab
2. See detailed validation results
3. Review any failed checks
4. Understand conversion quality

### 4. Download Result

1. Click "Results" tab
2. Click "⬇️ Download STEP File"
3. STEP file saved to your downloads

## Training the System

After several conversions, improve AI accuracy:

```bash
# Train models from verified data
curl -X POST http://localhost:8000/api/train \
  -H "Content-Type: application/json" \
  -d '{"force_retrain": true}'

# View metrics
curl http://localhost:8000/api/metrics | python -m json.tool

# Export learned mappings
curl http://localhost:8000/api/export/mappings?format=json > mappings.json
```

## Next Steps

After successful setup:

1. **Read Documentation**
   - `README.md` - Project overview
   - `backend/README.md` - Backend details
   - `frontend/README.md` - Frontend details

2. **Explore API**
   - Visit http://localhost:8000/docs
   - Interactive Swagger UI for testing endpoints
   - Try different endpoints manually

3. **Collect Training Data**
   - Convert 10-20 STL files manually
   - Verify each conversion is correct
   - This trains the AI models

4. **Customize**
   - Add LLM API keys to `.env` for semantic features
   - Adjust validation thresholds
   - Modify UI colors/layout

## Development Tips

### Useful Commands

```bash
# Check backend logs
tail -f /path/to/Implementation/backend/*.log

# View database contents
cd backend/
sqlite3 mappings.db
sqlite> SELECT COUNT(*) FROM mappings;
sqlite> SELECT * FROM mappings LIMIT 5;
sqlite> .quit

# Reset database
rm backend/mappings.db
# Database recreates automatically on next backend start

# Clear Node cache
cd frontend/
rm -rf node_modules package-lock.json
npm install

# View Python virtual environment
which python  # Linux/Mac
where python  # Windows

# Deactivate virtual environment
deactivate
```

### Code Organization

- **Backend API logic**: `backend/main.py`
- **ML models**: `backend/ai/*.py`
- **Database**: `backend/mapping_database.py`
- **React components**: `frontend/src/components/*.js`
- **Main app logic**: `frontend/src/App.js`

### Debugging

**Backend Debug Mode:**
```bash
# Add to main.py:
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend Debug Mode:**
- Open DevTools: F12
- Console tab: See all errors
- Network tab: Monitor API calls
- Application tab: Check stored data

## Stopping the Servers

To stop the application:

```bash
# In backend terminal: Press Ctrl+C
# In frontend terminal: Press Ctrl+C

# Or kill processes:
# Linux/Mac:
pkill -f "uvicorn"
pkill -f "npm start"

# Windows (PowerShell):
Get-Process | Where-Object {$_.ProcessName -like "*node*"} | Stop-Process
```

## Getting Help

If you encounter issues:

1. **Check error messages** - Read the full error output
2. **Review documentation** - See README.md files
3. **Check logs** - Backend logs show what went wrong
4. **Browser console** - Frontend errors shown in F12 → Console
5. **Restart everything** - Often fixes connection issues

## Success Indicators

You'll know everything is working when:

- ✅ Backend server starts without errors
- ✅ Frontend loads at http://localhost:3000
- ✅ No console errors in browser (F12)
- ✅ Can upload and convert STL files
- ✅ Conversion results display correctly
- ✅ Can download converted STEP files
- ✅ API endpoints respond (http://localhost:8000/docs)

## Environment Variables

Optional configuration in `backend/.env`:

```env
# LLM Integration (optional)
PADERBORN_AI_API_KEY=sk-...
ANTHROPIC_API_KEY=...

# Server Settings
SERVER_PORT=8000
SERVER_HOST=0.0.0.0

# Database
DATABASE_URL=sqlite:///mappings.db
```

## Next: Advanced Usage

Once setup is complete, see:
- `backend/README.md` for API integration details
- `frontend/README.md` for UI customization
- Main `README.md` for architecture overview
- Inline code comments for implementation details

---

**Setup Time**: ~5-10 minutes
**Required**: Python 3.9+, Node.js 16+, npm 7+
**Support**: Check README files and code documentation

**Happy Converting! 🎉**
