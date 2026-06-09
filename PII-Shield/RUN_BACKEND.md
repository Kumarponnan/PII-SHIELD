# 🛡️ PII Shield — How to Run the Backend

Everything you need to start the FastAPI backend, in one place.

---

## ⚡ TL;DR (Daily Start — after first-time setup)

```powershell
# From the PII-Shield directory
cd backend
..\venv\Scripts\activate        # Windows
python main.py
```

Open → **http://localhost:8000/docs**

---

## 🔧 First-Time Setup

Do this **once**. Skip to [Running the Server](#-running-the-server) on future starts.

### 1 — Check Python version

```powershell
python --version
```

> **Required**: Python 3.8 – 3.12.  
> Download from https://python.org/downloads if needed.

---

### 2 — Create a virtual environment

Open a terminal inside the `PII-Shield` folder:

```powershell
# Windows (PowerShell / CMD)
python -m venv venv
```

```bash
# macOS / Linux
python3 -m venv venv
```

---

### 3 — Activate the virtual environment

```powershell
# Windows — PowerShell
.\venv\Scripts\Activate.ps1

# Windows — CMD
venv\Scripts\activate.bat
```

```bash
# macOS / Linux
source venv/bin/activate
```

Your prompt changes to **(venv)** when active.

---

### 4 — Install dependencies

```powershell
cd backend
pip install -r requirements.txt
```

Installs: FastAPI, Uvicorn, Presidio, spaCy, Faker, Pydantic, python-docx, PyMuPDF, and more.  
**Expected time**: 2 – 5 minutes.

---

### 5 — Download the spaCy language model

```powershell
python -m spacy download en_core_web_sm
```

Downloads ~40 MB English NLP model. Required for name/location detection.

---

### 6 — Run the server (first-time verification)

```powershell
python main.py
```

**Expected output**:

```
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

✅ Setup complete.

---

## ▶️ Running the Server

### Standard start

```powershell
# 1. Navigate to PII-Shield directory
cd c:\Users\kumar\project\adaptiveintelligent\PII-Shield

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1       # PowerShell
# OR
venv\Scripts\activate.bat         # CMD

# 3. Go to backend folder
cd backend

# 4. Start the server
python main.py
```

---

### Alternative: Uvicorn directly (with auto-reload for development)

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

> `--reload` restarts the server automatically when you save a `.py` file.  
> **Do not use `--reload` in production.**

---

### Alternative: Different port

```powershell
uvicorn main:app --host 0.0.0.0 --port 8080
```

If you change the port, update the **AI Core API Endpoint** field in the extension popup to match (e.g. `http://localhost:8080`).

---

## ✅ Verify the Server Is Running

Open a **second** terminal (keep the first one running) and run:

```powershell
curl http://localhost:8000/health
```

**Expected response**:

```json
{
  "status": "healthy",
  "message": "PII Shield backend is running",
  "version": "1.0.0"
}
```

Or open in browser → **http://localhost:8000/health**

---

## 🔗 Useful URLs

| URL | Purpose |
|-----|---------|
| http://localhost:8000/health | Health check — is the server running? |
| http://localhost:8000/docs | **Swagger UI** — interactive API explorer |
| http://localhost:8000/redoc | ReDoc — clean API reference |
| http://localhost:8000/entities | List of all supported PII types |
| http://localhost:8000/ | API info & endpoint index |

---

## 📡 API Endpoints at a Glance

| Method | Endpoint | What it does |
|--------|----------|-------------|
| `GET` | `/health` | Server health check |
| `GET` | `/entities` | List supported PII entity types |
| `POST` | `/analyze` | Detect PII in a text string |
| `POST` | `/anonymize` | Replace detected PII with synthetic values |
| `POST` | `/document-anonymize` | Upload & anonymize a `.txt`, `.docx`, or `.pdf` file |

### Quick curl examples

```powershell
# Detect PII
curl -X POST http://localhost:8000/analyze `
  -H "Content-Type: application/json" `
  -d '{"text": "My name is Kumar and my email is kumar@gmail.com"}'

# Anonymize PII
curl -X POST http://localhost:8000/anonymize `
  -H "Content-Type: application/json" `
  -d '{
    "text": "My email is kumar@gmail.com",
    "entities": [
      {"entity_type": "EMAIL_ADDRESS", "start": 12, "end": 27,
       "score": 0.99, "text": "kumar@gmail.com"}
    ]
  }'
```

---

## 🧪 Running Tests

```powershell
# From the PII-Shield directory, with venv active
cd backend
pytest ..\tests\ -v
```

Run a single test file:

```powershell
pytest ..\tests\test_detector.py -v
pytest ..\tests\test_anonymizer.py -v
pytest ..\tests\test_api.py -v
```

---

## 🐛 Common Errors & Fixes

### ❌ `python: command not found`

```powershell
# Try 'py' instead on Windows
py -3.12 -m venv venv
```

Or reinstall Python and **check "Add to PATH"** during installation.

---

### ❌ `Activate.ps1 cannot be loaded — execution policy`

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then try activating again.

---

### ❌ `Error loading spaCy model 'en_core_web_sm'`

```powershell
python -m spacy download en_core_web_sm
```

If that fails (network issues):

```powershell
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl
```

---

### ❌ `Address already in use` / Port 8000 busy

```powershell
# Find what is using port 8000
netstat -ano | findstr :8000

# Kill it (replace 1234 with the actual PID from above)
taskkill /PID 1234 /F
```

Or start on a different port:

```powershell
uvicorn main:app --port 8080
```

---

### ❌ Extension shows "Client-Side Mode" (cannot reach backend)

1. Confirm the server is running: `curl http://localhost:8000/health`
2. Open extension popup → check **AI Core API Endpoint** = `http://localhost:8000`
3. Reload the extension at `chrome://extensions/` if you changed the port

---

### ❌ `ModuleNotFoundError` when starting server

Your venv is not active. Run:

```powershell
.\venv\Scripts\Activate.ps1   # from PII-Shield directory
```

Then retry `python main.py` from the `backend/` folder.

---

## 🛑 Stopping the Server

Press **`Ctrl + C`** in the terminal where the server is running.

---

## 📁 Backend File Reference

```
PII-Shield/
└── backend/
    ├── main.py                  ← Entry point — run this
    ├── pii_detector.py          ← Presidio + spaCy detection engine
    ├── anonymizer.py            ← Synthetic value generation + doc support
    ├── requirements.txt         ← All Python dependencies
    └── recognizers/
        ├── aadhaar_recognizer.py
        ├── pan_recognizer.py
        ├── passport_recognizer.py
        └── mobile_recognizer.py
```

---

*PII Shield v1.0.1 · FastAPI backend · Runs on http://localhost:8000*
