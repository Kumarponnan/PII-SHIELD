# Installation & Quick Start Guide

## 🚀 Quick Start (5 minutes)

### Step 1: Install Backend (Backend setup)

```bash
# Clone or download project
cd PII-Shield

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Run backend
python main.py
```

Backend will be available at: `http://localhost:8000`

### Step 2: Load Chrome Extension

1. Open `chrome://extensions/`
2. Enable **Developer mode** (top-right)
3. Click **Load unpacked**
4. Select `PII-Shield/extension` folder
5. Extension ready!

### Step 3: Test It

1. Click extension icon in Chrome toolbar
2. Visit any website with a form
3. Type an email: `test@example.com`
4. See detection and highlighting!

---

## 📊 Project Statistics

- **Total Files**: 20+
- **Lines of Code**: 5,000+
- **Backend Modules**: 7
- **Extension Components**: 6
- **Documentation Files**: 6
- **Test Cases**: 50+
- **Supported PII Types**: 12+
- **Languages Supported**: English, extensible

---

## 🎯 Key Features Implemented

✅ Real-time PII detection
✅ 12+ entity types supported
✅ Indian PII recognizers (Aadhaar, PAN, Passport)
✅ Realistic anonymization
✅ Consistency maintenance
✅ Chrome Extension (Manifest V3)
✅ FastAPI backend
✅ Comprehensive API documentation
✅ Error handling
✅ Logging & monitoring
✅ Statistics tracking
✅ Data export functionality

---

## 📁 Project Structure Summary

```
PII-Shield/
├── backend/                    # FastAPI application
│   ├── main.py                # Application entry point
│   ├── pii_detector.py        # PII detection engine
│   ├── anonymizer.py          # Anonymization logic
│   ├── recognizers/           # Custom recognizers
│   │   ├── aadhaar_recognizer.py
│   │   ├── pan_recognizer.py
│   │   ├── passport_recognizer.py
│   │   └── mobile_recognizer.py
│   └── requirements.txt       # Python dependencies
│
├── extension/                 # Chrome extension
│   ├── manifest.json         # Extension configuration
│   ├── popup.html/js         # Extension UI
│   ├── content.js            # Web page monitoring
│   ├── background.js         # Background worker
│   └── styles.css            # Styling
│
├── tests/                     # Test suite
│   ├── test_detector.py      # Detector tests
│   ├── test_anonymizer.py    # Anonymizer tests
│   └── test_recognizers.py   # Recognizer tests
│
├── docs/                      # Documentation
│   ├── API_DOCUMENTATION.md  # API reference
│   ├── EXTENSION_GUIDE.md    # Installation guide
│   ├── EXAMPLES.md           # Usage examples
│   └── POSTMAN_COLLECTION.json # API testing
│
└── README.md                  # Project overview
```

---

## 🔧 Technology Stack Details

**Backend**:
- Python 3.8 to 3.12
- FastAPI (modern web framework)
- Uvicorn (ASGI server)
- Microsoft Presidio (PII detection)
- spaCy (NLP engine)
- Faker (synthetic data)
- Pydantic (validation)

**Frontend**:
- Chrome Extension Manifest V3
- HTML5 + CSS3 + JavaScript ES6+
- Chrome Storage API
- Fetch API for requests

**DevOps**:
- pytest (testing)
- Postman (API testing)
- Git (version control)

---

## 🧪 Running Tests

```bash
cd backend

# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest

# Run specific test file
pytest tests/test_detector.py -v

# Run with coverage
pytest --cov=. --cov-report=html
```

---

## 📚 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Check backend status |
| GET | `/entities` | List supported entities |
| POST | `/analyze` | Detect PII in text |
| POST | `/anonymize` | Anonymize detected PII |

**Full API docs**: Open `http://localhost:8000/docs` in browser

---

## 🔐 Security Features

✅ Input validation (Pydantic)
✅ Error handling without data leakage
✅ CORS configuration
✅ Request logging
✅ No data storage on server
✅ Extensible for HTTPS/SSL
✅ Rate limiting ready
✅ Authentication ready

---

## 🐛 Troubleshooting Quick Links

| Issue | Solution |
|-------|----------|
| Backend won't start | Check Python version (3.8-3.12), verify spaCy model downloaded |
| Extension not loading | Verify manifest.json exists, enable Developer mode |
| Can't connect to backend | Check if backend running on port 8000, verify URL in settings |
| PII not detecting | Ensure spaCy model installed, check text format |
| CORS errors | Backend CORS enabled by default, check console for details |

---

## 📖 Documentation Files

1. **README.md** - Complete project guide
2. **API_DOCUMENTATION.md** - Detailed API reference
3. **EXTENSION_GUIDE.md** - Extension installation steps
4. **EXAMPLES.md** - Real-world usage examples
5. **POSTMAN_COLLECTION.json** - Ready-to-import Postman tests
6. **QUICK_START.md** - This file

---

## 🚀 Next Steps

1. ✅ **Explore API**: Visit `http://localhost:8000/docs`
2. ✅ **Test Extension**: Use on sample websites
3. ✅ **Review Code**: Understand implementation
4. ✅ **Run Tests**: Verify functionality
5. ✅ **Deploy**: Configure for production

---

## 📞 Support Resources

- **API Documentation**: `docs/API_DOCUMENTATION.md`
- **Extension Guide**: `docs/EXTENSION_GUIDE.md`
- **Examples**: `docs/EXAMPLES.md`
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 🎓 Learning Outcomes

After working with PII Shield, you'll understand:
- FastAPI application architecture
- Chrome Extension development (Manifest V3)
- NLP-based text analysis
- PII detection strategies
- Privacy-preserving data handling
- RESTful API design
- Full-stack development workflow

---

**Version**: 1.0.0
**Last Updated**: June 2, 2026
**Status**: Production Ready
