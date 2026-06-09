# PII Shield - Adaptive Intelligent Redaction System

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation Guide](#installation-guide)
- [Backend Setup](#backend-setup)
- [Extension Installation](#extension-installation)
- [API Documentation](#api-documentation)
- [Usage Examples](#usage-examples)
- [Configuration](#configuration)
- [Testing](#testing)
- [Security Considerations](#security-considerations)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

**PII Shield** is a browser-based privacy protection system that detects and anonymizes Personally Identifiable Information (PII) before it is submitted on websites. It combines Microsoft Presidio, spaCy NLP, and custom Indian-specific recognizers to provide comprehensive PII detection.

### Key Benefits
- Real-time monitoring of form inputs
- Automatic PII detection and anonymization
- Consistency across multiple occurrences of the same PII
- Support for Indian-specific PII (Aadhaar, PAN, Passport)
- Browser-based with zero server storage of user data
- Easy installation as Chrome Extension

---

## ✨ Features

### 1. **Real-Time PII Detection**
- Monitors user input fields on websites
- Immediate notification when sensitive data is detected
- Non-intrusive background operation

### 2. **Comprehensive PII Coverage**
- Person names
- Email addresses
- Phone numbers
- Locations
- Aadhaar numbers (Indian)
- Passport numbers (Indian)
- PAN numbers (Indian)
- Mobile numbers (Indian)
- Credit card numbers
- IP addresses
- URLs

### 3. **Hybrid Detection Approach**
- Microsoft Presidio Analyzer for standard PII
- spaCy NLP for Named Entity Recognition
- Custom regex-based recognizers for Indian-specific PII
- Configurable confidence thresholds

### 4. **Realistic Anonymization**
- Replaces detected PII with synthetic but realistic values
- Uses Faker library for generating convincing replacement data
- Maintains consistency: same PII → same replacement throughout text

### 5. **Privacy-Focused Architecture**
- No user data stored on servers
- All processing can be done locally
- HTTPS support for secure transmission
- Full control over privacy settings

### 6. **User-Friendly Interface**
- Intuitive Chrome Extension popup
- Real-time statistics tracking
- Settings customization
- Data export functionality

---

## 🛠 Technology Stack

### Backend
- **Python 3.8-3.12**: Programming language
- **FastAPI**: Modern web framework
- **Uvicorn**: ASGI web server
- **Pydantic**: Data validation
- **Microsoft Presidio**: PII detection engine
- **spaCy**: Natural Language Processing
- **Faker**: Synthetic data generation

### Frontend
- **Chrome Extension (Manifest V3)**: Browser extension framework
- **HTML5**: Markup language
- **CSS3**: Styling with modern features
- **JavaScript (ES6+)**: Interactive functionality
- **Chrome Storage API**: Local data persistence

### Tools & Services
- **Postman**: API testing and documentation
- **pytest**: Python testing framework

---

## 📁 Project Structure

```
PII-Shield/
│
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── pii_detector.py        # PII detection logic
│   ├── anonymizer.py          # PII anonymization logic
│   ├── recognizers/
│   │   ├── aadhaar_recognizer.py      # Aadhaar number detection
│   │   ├── pan_recognizer.py          # PAN number detection
│   │   ├── passport_recognizer.py     # Passport detection
│   │   └── mobile_recognizer.py       # Mobile number detection
│   ├── requirements.txt        # Python dependencies
│   └── __init__.py            # Package initialization
│
├── extension/
│   ├── manifest.json          # Extension manifest
│   ├── popup.html            # Extension popup UI
│   ├── popup.js              # Popup functionality
│   ├── content.js            # Content script for web pages
│   ├── background.js         # Background service worker
│   ├── styles.css            # Extension styling
│   └── images/               # Extension icons
│
├── tests/
│   ├── test_detector.py      # Unit tests for detector
│   ├── test_anonymizer.py    # Unit tests for anonymizer
│   ├── test_recognizers.py   # Unit tests for recognizers
│   └── test_api.py           # Integration tests for API
│
├── docs/
│   ├── API_DOCUMENTATION.md  # Detailed API docs
│   ├── POSTMAN_COLLECTION.md # Postman collection
│   ├── EXTENSION_GUIDE.md    # Extension installation guide
│   └── EXAMPLES.md           # Usage examples
│
└── README.md                 # This file
```

---

## 🚀 Installation Guide

### Prerequisites

- **Python 3.8 to 3.12**
- **pip** (Python package manager)
- **Google Chrome** browser (version 88+)
- **Git** (optional, for cloning repository)

### System Requirements

- RAM: Minimum 4GB (recommended 8GB)
- Disk space: Minimum 2GB for dependencies
- Operating System: Windows, macOS, or Linux

---

## 🔧 Backend Setup

### Step 1: Clone Repository

```bash
# Navigate to your desired directory
cd ~/Documents

# Clone the repository (or download and extract)
git clone https://github.com/yourusername/PII-Shield.git
cd PII-Shield
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
cd backend
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm
```

### Step 4: Run Backend Server

```bash
# Make sure you're in the backend directory
# and virtual environment is activated

python main.py
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Step 5: Verify Backend

Open your browser and visit:
```
http://localhost:8000/docs
```

You should see the interactive API documentation.

---

## 🎨 Extension Installation

### Method 1: Load Unpacked Extension (Development)

1. **Open Chrome Extensions Page**
   - Go to `chrome://extensions/`
   - OR: Menu → Settings → Extensions

2. **Enable Developer Mode**
   - Toggle "Developer mode" in the top-right corner

3. **Load Extension**
   - Click "Load unpacked"
   - Navigate to `PII-Shield/extension` folder
   - Select the extension folder

4. **Verify Installation**
   - You should see "PII Shield" in your extensions list
   - Extension icon appears in the Chrome toolbar

### Method 2: Package as CRX (Production)

```bash
# This requires Chrome developer tools
# For detailed instructions, see EXTENSION_GUIDE.md
```

### Troubleshooting Extension Loading

**Issue**: "This file was not found"
- Solution: Make sure `manifest.json` is in the extension folder

**Issue**: Extension appears disabled
- Solution: Check the error message, ensure all files are present

**Issue**: Cannot connect to backend
- Solution: Update backend URL in extension settings to match your server

---

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### 1. Health Check

**Endpoint**: `GET /health`

**Description**: Check if the backend is running

**Response**:
```json
{
  "status": "healthy",
  "message": "PII Shield backend is running",
  "version": "1.0.0"
}
```

---

### 2. Analyze PII

**Endpoint**: `POST /analyze`

**Description**: Detect PII entities in text

**Request Body**:
```json
{
  "text": "My name is Kumar. My email is kumar@gmail.com and phone is 9876543210.",
  "language": "en"
}
```

**Response**:
```json
{
  "status": "success",
  "detected_entities": [
    {
      "entity_type": "PERSON",
      "start": 11,
      "end": 16,
      "score": 0.95,
      "text": "Kumar"
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "start": 32,
      "end": 50,
      "score": 0.99,
      "text": "kumar@gmail.com"
    },
    {
      "entity_type": "PHONE_NUMBER",
      "start": 65,
      "end": 75,
      "score": 0.92,
      "text": "9876543210"
    }
  ],
  "entity_count": 3,
  "message": "Analysis complete. Found 3 PII entities."
}
```

---

### 3. Anonymize PII

**Endpoint**: `POST /anonymize`

**Description**: Replace detected PII with synthetic values

**Request Body**:
```json
{
  "text": "My name is Kumar. My email is kumar@gmail.com and phone is 9876543210.",
  "entities": [
    {
      "entity_type": "PERSON",
      "start": 11,
      "end": 16,
      "score": 0.95,
      "text": "Kumar"
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "start": 32,
      "end": 50,
      "score": 0.99,
      "text": "kumar@gmail.com"
    }
  ],
  "language": "en"
}
```

**Response**:
```json
{
  "status": "success",
  "original_text": "My name is Kumar. My email is kumar@gmail.com and phone is 9876543210.",
  "anonymized_text": "My name is Arjun Sharma. My email is arjun.sharma@example.com and phone is 9876543210.",
  "replacements": [
    {
      "original": "Kumar",
      "synthetic": "Arjun Sharma",
      "entity_type": "PERSON",
      "position": {
        "start": 11,
        "end": 16
      }
    },
    {
      "original": "kumar@gmail.com",
      "synthetic": "arjun.sharma@example.com",
      "entity_type": "EMAIL_ADDRESS",
      "position": {
        "start": 32,
        "end": 50
      }
    }
  ],
  "entity_summary": {
    "PERSON": 1,
    "EMAIL_ADDRESS": 1
  },
  "message": "Anonymization complete. 2 entities replaced."
}
```

---

### 4. Get Supported Entities

**Endpoint**: `GET /entities`

**Description**: List all supported PII entity types

**Response**:
```json
{
  "status": "success",
  "supported_entities": [
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "LOCATION",
    "AADHAAR",
    "PAN",
    "PASSPORT",
    "MOBILE",
    "CREDIT_CARD",
    "IP_ADDRESS",
    "URL",
    "ORGANIZATION"
  ],
  "count": 12
}
```

---

## 💡 Usage Examples

### Example 1: Detecting Names

**Input**:
```
"Contact John Doe at his office in New York"
```

**Detected Entities**:
- PERSON: John Doe (confidence: 0.95)
- LOCATION: New York (confidence: 0.92)

---

### Example 2: Email and Phone Detection

**Input**:
```
"Send feedback to support@example.com or call +91 9876543210"
```

**Detected Entities**:
- EMAIL_ADDRESS: support@example.com (confidence: 0.99)
- PHONE_NUMBER: +91 9876543210 (confidence: 0.95)

---

### Example 3: Indian PII Detection

**Input**:
```
"My Aadhaar is 1234 5678 9012, PAN is ABCDE1234F, and Passport is A12345678"
```

**Detected Entities**:
- AADHAAR: 1234 5678 9012 (confidence: 0.90)
- PAN: ABCDE1234F (confidence: 0.95)
- PASSPORT: A12345678 (confidence: 0.92)

---

### Example 4: Consistency in Anonymization

**Input**:
```
"My name is Kumar and Kumar's email is kumar123@gmail.com. Contact Kumar if needed."
```

**Output** (with consistent replacement):
```
"My name is Rajesh and Rajesh's email is rajesh.kumar@example.com. Contact Rajesh if needed."
```

Notice: "Kumar" is always replaced with "Rajesh" (consistent)

---

## ⚙️ Configuration

### Backend Configuration

**File**: `backend/main.py`

```python
# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this to specific extension origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Server settings
if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",      # Change to "127.0.0.1" for localhost only
        port=8000,
        log_level="info",
        reload=False
    )
```

### Extension Configuration

**File**: `extension/popup.html`

Settings available in the popup:
- **Enable PII Shield**: Toggle on/off
- **Auto Redact Before Submit**: Automatically redact before form submission
- **Show Notifications**: Display alerts for detected PII
- **Backend URL**: Configure backend endpoint

---

## 🧪 Testing

### Run Backend Tests

```bash
cd backend
pip install pytest

# Run all tests
pytest

# Run specific test file
pytest tests/test_detector.py -v

# Run with coverage
pytest --cov=. --cov-report=html
```

### Test Examples

See `tests/` directory for comprehensive test cases:

- `test_detector.py` - PII detection tests
- `test_anonymizer.py` - Anonymization tests
- `test_recognizers.py` - Custom recognizer tests
- `test_api.py` - API endpoint tests

---

## 🔒 Security Considerations

### Best Practices Implemented

1. **Input Validation**
   - All inputs validated with Pydantic
   - Maximum length restrictions (10,000 characters)
   - Type checking and sanitization

2. **Error Handling**
   - Comprehensive exception handling
   - No sensitive data in error messages
   - Proper HTTP status codes

3. **CORS Security**
   - In production, specify exact extension origin
   - Disable wildcard origins in live environment

4. **Logging & Monitoring**
   - Comprehensive request/response logging
   - Error tracking without sensitive data
   - Performance monitoring

### Recommendations for Production

```python
# Change CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["chrome-extension://YOUR_EXTENSION_ID"],
    allow_credentials=False,
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

# Run with SSL
uvicorn.run(app, ssl_keyfile="key.pem", ssl_certfile="cert.pem")

# Use environment variables for sensitive data
import os
BACKEND_PORT = os.getenv("BACKEND_PORT", 8000)
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. **"Could not connect to backend"**

**Problem**: Extension can't reach the backend server

**Solutions**:
```bash
# Check if backend is running
curl http://localhost:8000/health

# Verify backend URL in extension settings
# Should be: http://localhost:8000

# Check firewall settings
# Allow port 8000
```

---

#### 2. **"Module not found: presidio_analyzer"**

**Problem**: Missing Python dependencies

**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Verify installation
pip list | grep presidio
```

---

#### 3. **"spaCy model not found"**

**Problem**: NLP model not downloaded

**Solution**:
```bash
# Download the model
python -m spacy download en_core_web_sm

# Verify
python -c "import spacy; print(spacy.load('en_core_web_sm'))"
```

---

#### 4. **"Extension not loading"**

**Problem**: Chrome can't load the extension

**Solutions**:
- Verify `manifest.json` exists and is valid JSON
- Check file permissions
- Reload extension (click reload button in chrome://extensions)
- Check Chrome version compatibility (88+)

---

#### 5. **"CORS error when calling API"**

**Problem**: Browser blocks API requests

**Solution**:
```bash
# Ensure backend is running with CORS enabled
# Check backend logs for CORS errors
# Verify backend URL matches in settings
```

---

## 📖 Additional Documentation

- [API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) - Detailed API reference
- [POSTMAN_COLLECTION.md](docs/POSTMAN_COLLECTION.md) - Postman collection for testing
- [EXTENSION_GUIDE.md](docs/EXTENSION_GUIDE.md) - Detailed extension installation
- [EXAMPLES.md](docs/EXAMPLES.md) - More usage examples

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable names
- Add docstrings to functions
- Include type hints

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👨‍💼 Author

**PII Shield Development Team**

- Project: Adaptive Intelligent Redaction System
- Contact: support@pii-shield.dev
- GitHub: https://github.com/yourusername/PII-Shield

---

## 🙏 Acknowledgments

- **Microsoft Presidio** - PII detection engine
- **spaCy** - Natural Language Processing
- **Faker** - Synthetic data generation
- **FastAPI** - Web framework
- **Chrome Extension** - Browser extension platform

---

## 📞 Support

For issues, questions, or feedback:

1. Check the [Troubleshooting](#troubleshooting) section
2. Review [API Documentation](docs/API_DOCUMENTATION.md)
3. Search existing [GitHub Issues](https://github.com/yourusername/PII-Shield/issues)
4. Create a new issue with detailed information

---

## 🗂️ Screenshots

### Extension Popup
```
[Placeholder: Screenshot of extension popup showing statistics]
```

### PII Detection Example
```
[Placeholder: Screenshot showing detected PII highlighted in form]
```

### API Documentation
```
[Placeholder: Screenshot of Swagger API documentation]
```

---

**Last Updated**: June 2, 2026
**Version**: 1.0.0
**Status**: Production Ready
