# 🛡️ PII Shield - Comprehensive Installation & Setup

## Complete Installation Guide

### ⏱️ Total Setup Time: 15-20 minutes

---

## 📋 Prerequisites

Before you start, ensure you have:

- **Python 3.8 to 3.12** - [Download](https://www.python.org/downloads/)
- **pip** - Comes with Python
- **Google Chrome** (version 88+) - [Download](https://www.google.com/chrome/)
- **Text Editor/IDE** - VS Code recommended
- **Git** (optional) - [Download](https://git-scm.com/)
- **4GB+ RAM** recommended
- **2GB+ Disk space**

---

## 🔧 Step-by-Step Installation

### Phase 1: Backend Setup (10 minutes)

#### Step 1.1: Navigate to Project Directory

```bash
cd c:\Users\kumar\OneDrive\Documents\adaptiveintelligent\PII-Shield
```

#### Step 1.2: Create Virtual Environment

**Windows:**
```bash
py -3.12 -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Expected Output**: Your terminal should show `(venv)` prefix

#### Step 1.3: Navigate to Backend

```bash
cd backend
```

#### Step 1.4: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- Uvicorn (server)
- Presidio (PII detection)
- spaCy (NLP)
- Faker (synthetic data)
- Pydantic (validation)

**Expected Time**: 2-5 minutes depending on internet speed

#### Step 1.5: Download spaCy Model

```bash
python -m spacy download en_core_web_sm
```

This downloads the English language model (~40MB)

**Expected Time**: 1-2 minutes

#### Step 1.6: Test Backend

```bash
# Start the server
python main.py
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

#### Step 1.7: Verify Backend (in new terminal)

Keep the first terminal running and open a new one:

```bash
# Windows
curl http://localhost:8000/health

# macOS/Linux
curl http://localhost:8000/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "message": "PII Shield backend is running",
  "version": "1.0.0"
}
```

✅ **Backend setup complete!**

---

### Phase 2: Chrome Extension Setup (5 minutes)

#### Step 2.1: Open Chrome

Launch Google Chrome browser.

#### Step 2.2: Go to Extensions Page

**Method A**: Using URL
1. Type `chrome://extensions/` in address bar
2. Press Enter

**Method B**: Using Menu
1. Click ⋮ menu (top-right)
2. Settings → Extensions → Manage extensions

#### Step 2.3: Enable Developer Mode

Look for **Developer mode** toggle in the top-right corner:
- Click to enable (toggle turns blue)

*Screenshot: [Developer mode should be ON]*

#### Step 2.4: Load Extension

1. Click **Load unpacked** button (appears after enabling Developer mode)
2. Navigate to: `c:\Users\kumar\OneDrive\Documents\adaptiveintelligent\PII-Shield\extension`
3. Select the **extension** folder
4. Click **Select Folder**

**Expected**: You should see PII Shield extension in your list with a blue puzzle icon

#### Step 2.5: Verify Extension

- Extension appears in `chrome://extensions/`
- Blue puzzle icon appears in Chrome toolbar
- Status shows **enabled**

✅ **Extension setup complete!**

---

## 🧪 Test the System

### Test 1: API Documentation

1. Keep backend running (first terminal)
2. Open browser: `http://localhost:8000/docs`
3. You should see Swagger UI with all API endpoints
4. Try the **GET /health** endpoint to verify

### Test 2: Extension on a Website

1. Click the PII Shield icon in Chrome toolbar
2. You should see the extension popup with:
   - Status indicator
   - Settings options
   - Statistics
3. Visit any website (e.g., `example.com`)
4. Type in a form field: `john@example.com`
5. You should see:
   - Input field highlighted in red
   - Browser notification (if enabled)
   - Statistics updated in popup

### Test 3: Backend API with Postman

1. Open Postman (or use curl)
2. Import `docs/POSTMAN_COLLECTION.json`
3. Try the **Analyze** request
4. You should get back detected PII entities

---

## 📚 Configuration

### Backend Configuration

**File**: `backend/main.py` (lines 290-296)

Default settings:
- Host: `0.0.0.0` (accessible from any machine)
- Port: `8000`
- Auto-reload: `False`

To change:
```python
if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",  # Only localhost
        port=8000,
        reload=False
    )
```

### Extension Configuration

**File**: `extension/popup.html`

Default backend URL: `http://localhost:8000`

To change in extension:
1. Click extension icon
2. Find **Backend URL** field
3. Update to your backend address

---

## 🐛 Troubleshooting

### Issue: "Command 'python' not found"

**Solution for Windows**:
- Python is likely not in your PATH
- Install Python 3.12 or earlier from https://www.python.org/downloads/
- During installation, **CHECK** the box "Add python.exe to PATH"
- Recreate the virtual environment with `py -3.12 -m venv venv`
- Restart your terminal and try again

**Solution for macOS/Linux**:
```bash
# Use python3 instead
python3 -m venv venv
source venv/bin/activate
```

---

### Issue: "pip: command not found"

**Solution**:
```bash
# Ensure pip is installed
python -m pip --version

# If not, install pip
python -m ensurepip --upgrade
```

---

### Issue: "spaCy model download fails"

**Solution**:
```bash
# Try alternative download method
python -m spacy download en_core_web_sm --user

# Or manually download and install
curl https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl -O
pip install en_core_web_sm-3.7.1-py3-none-any.whl
```

---

### Issue: "Cannot connect to backend" from extension

**Solution**:
1. Verify backend is running: `curl http://localhost:8000/health`
2. Check extension Backend URL in popup settings
3. Ensure both use same port (8000 by default)
4. Check firewall isn't blocking port 8000

**Windows Firewall**:
```bash
# Allow Python through firewall
netsh advfirewall firewall add rule name="Python" dir=in action=allow program="C:\Python39\python.exe" enable=yes
```

---

### Issue: "Extension is corrupted or couldn't be loaded"

**Solution**:
1. Verify `manifest.json` exists in extension folder
2. Validate JSON syntax (open in VS Code)
3. Check all required files exist:
   - `manifest.json`
   - `popup.html`, `popup.js`
   - `content.js`, `background.js`
   - `styles.css`
4. Reload extension (click reload ↻ button)

---

### Issue: "Port 8000 already in use"

**Solution**:
```bash
# Find what's using port 8000
# Windows
netstat -ano | findstr :8000

# Kill process (replace PID with actual number)
taskkill /PID <PID> /F

# Or use different port in main.py
uvicorn.run(app, port=8001)
```

---

## 🧪 Running Tests

```bash
# From project root
cd backend

# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_detector.py -v

# Run with coverage
pytest --cov=. --cov-report=html

# View coverage report
# Open htmlcov/index.html in browser
```

---

## 📊 Verification Checklist

Before using in production, verify:

- [ ] Backend running on port 8000
- [ ] `curl http://localhost:8000/health` returns "healthy"
- [ ] Extension installed in Chrome
- [ ] Extension can see backend status as "connected"
- [ ] Can type in form fields without errors
- [ ] PII detection highlights input fields
- [ ] Notifications appear for detected PII
- [ ] Extension popup shows statistics
- [ ] All tests pass: `pytest`
- [ ] API Swagger docs visible: `http://localhost:8000/docs`

---

## 🚀 Next Steps

1. **Explore API**: Open `http://localhost:8000/docs`
2. **Review Examples**: Check `docs/EXAMPLES.md`
3. **Test More Scenarios**: Try different PII types
4. **Read Documentation**: See `README.md` for full guide
5. **Customize**: Modify settings for your needs

---

## 🎓 Understanding the System

### How It Works:

1. **User types in form field** → Extension content script detects input
2. **Content script sends text** → Backend API for analysis
3. **Backend analyzes** → Microsoft Presidio + spaCy + custom recognizers
4. **Returns detected entities** → Content script highlights
5. **On form submit** → Optional: Backend anonymizes before sending

### Architecture:

```
┌─────────────────────────────────────────────┐
│         Google Chrome Browser               │
├─────────────────────────────────────────────┤
│  PII Shield Chrome Extension (Manifest V3)  │
│  ├── content.js (monitors forms)            │
│  ├── popup.js (settings & stats)            │
│  └── background.js (notifications)          │
└──────────────────┬──────────────────────────┘
                   │ HTTP/HTTPS
                   ↓
┌──────────────────────────────────────────────┐
│     FastAPI Backend (port 8000)              │
│  ├── /analyze endpoint                       │
│  ├── /anonymize endpoint                     │
│  └── PII Detection Engine                    │
│      ├── Microsoft Presidio                  │
│      ├── spaCy NLP                           │
│      └── Custom Recognizers (Indian PII)     │
└──────────────────────────────────────────────┘
```

---

## 💡 Pro Tips

1. **Keep backend running**: Use screen/tmux to keep terminal session alive
2. **Multiple Chrome profiles**: Test extension on different profiles
3. **Check logs**: Look at terminal output for debugging
4. **Export data**: Use extension popup to export statistics
5. **Reset stats**: Clear data anytime from popup settings

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Complete project guide (400+ lines) |
| `QUICK_START.md` | Quick reference guide |
| `PROJECT_SUMMARY.md` | Project completion summary |
| `docs/API_DOCUMENTATION.md` | Detailed API reference |
| `docs/EXTENSION_GUIDE.md` | Extension setup & troubleshooting |
| `docs/EXAMPLES.md` | Real-world usage examples |
| `docs/POSTMAN_COLLECTION.json` | Ready-to-import API tests |

---

## 🔐 Security Notes

- **No data stored** on servers
- **All processing** can be local
- **HTTPS ready** for production
- **CORS enabled** for extension only
- **Input validated** at all levels
- **Error messages** don't leak sensitive data

---

## 🎉 You're All Set!

Congratulations! Your PII Shield system is ready to use.

### Quick Links:
- **API Docs**: http://localhost:8000/docs
- **Backend Health**: http://localhost:8000/health
- **Extension**: Check Chrome toolbar for icon
- **Project Root**: `c:\Users\kumar\OneDrive\Documents\adaptiveintelligent\PII-Shield`

---

## 📞 Need Help?

1. Check this file for common issues
2. Review `docs/EXTENSION_GUIDE.md` for extension help
3. Read `docs/API_DOCUMENTATION.md` for API details
4. See `docs/EXAMPLES.md` for usage examples
5. Check terminal/browser console for error messages

---

## 📝 Version Information

- **Project Version**: 1.0.0
- **Python Version**: 3.8-3.12
- **Chrome Version**: 88+
- **Last Updated**: June 2, 2026

---

**Happy PII Shielding!** 🛡️

*Remember: Privacy is a right, not a privilege.*
