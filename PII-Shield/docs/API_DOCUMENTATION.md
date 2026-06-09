# PII Shield - API Documentation

## Complete API Reference

### Base URL
```
http://localhost:8000
```

### Content-Type
All requests and responses use:
```
Content-Type: application/json
```

---

## Endpoints

### 1. Health Check

**Endpoint**: `GET /health`

**Purpose**: Check if backend service is running and healthy

**Parameters**: None

**Request Example**:
```bash
curl -X GET "http://localhost:8000/health"
```

**Response (200 OK)**:
```json
{
  "status": "healthy",
  "message": "PII Shield backend is running",
  "version": "1.0.0"
}
```

**Possible Status Codes**:
- `200`: Service is healthy and running
- `500`: Service is down or experiencing issues

---

### 2. Get Supported Entities

**Endpoint**: `GET /entities`

**Purpose**: List all PII entity types supported by the system

**Parameters**: None

**Request Example**:
```bash
curl -X GET "http://localhost:8000/entities"
```

**Response (200 OK)**:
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

**Entity Descriptions**:

| Entity Type | Description | Example |
|-------------|-------------|---------|
| PERSON | Person's full name | John Smith |
| EMAIL_ADDRESS | Email address | john@example.com |
| PHONE_NUMBER | Phone number | +91 9876543210 |
| LOCATION | Geographic location | New York, India |
| AADHAAR | Indian Aadhaar number | 1234 5678 9012 |
| PAN | Indian PAN number | ABCDE1234F |
| PASSPORT | Passport number | A12345678 |
| MOBILE | Indian mobile number | 9876543210 |
| CREDIT_CARD | Credit card number | 4532-1111-2222-3333 |
| IP_ADDRESS | IP address | 192.168.1.1 |
| URL | Web URL | https://example.com |
| ORGANIZATION | Organization name | Google Inc |

---

### 3. Analyze PII

**Endpoint**: `POST /analyze`

**Purpose**: Detect PII entities in provided text

**Request Body**:
```json
{
  "text": "string (required, max 10000 chars)",
  "language": "string (optional, default: 'en')"
}
```

**Request Example**:
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "My name is Kumar. Email: kumar@example.com. Phone: 9876543210",
    "language": "en"
  }'
```

**Response (200 OK)**:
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
      "start": 25,
      "end": 43,
      "score": 0.99,
      "text": "kumar@example.com"
    },
    {
      "entity_type": "PHONE_NUMBER",
      "start": 52,
      "end": 62,
      "score": 0.92,
      "text": "9876543210"
    }
  ],
  "entity_count": 3,
  "message": "Analysis complete. Found 3 PII entities."
}
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| status | string | "success" or "error" |
| detected_entities | array | List of detected PII entities |
| entity_count | integer | Number of entities found |
| message | string | Human-readable message |

**Entity Object Fields**:

| Field | Type | Description |
|-------|------|-------------|
| entity_type | string | Type of PII entity |
| start | integer | Character position where entity starts |
| end | integer | Character position where entity ends |
| score | float | Confidence score (0.0 - 1.0) |
| text | string | Actual text of the entity |

**Error Responses**:

```json
{
  "status": "error",
  "error": "Validation Error",
  "message": "Text cannot be empty or whitespace only"
}
```

Possible HTTP status codes:
- `200`: Analysis successful
- `400`: Bad request (invalid input)
- `500`: Server error

---

### 4. Anonymize PII

**Endpoint**: `POST /anonymize`

**Purpose**: Replace detected PII entities with synthetic values

**Request Body**:
```json
{
  "text": "string (required, original text)",
  "entities": [
    {
      "entity_type": "string",
      "start": "integer",
      "end": "integer",
      "score": "float",
      "text": "string"
    }
  ],
  "language": "string (optional, default: 'en')"
}
```

**Request Example**:
```bash
curl -X POST "http://localhost:8000/anonymize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "My name is Kumar and email is kumar@example.com",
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
        "text": "kumar@example.com"
      }
    ]
  }'
```

**Response (200 OK)**:
```json
{
  "status": "success",
  "original_text": "My name is Kumar and email is kumar@example.com",
  "anonymized_text": "My name is Rajesh and email is rajesh.kumar@example.com",
  "replacements": [
    {
      "original": "Kumar",
      "synthetic": "Rajesh",
      "entity_type": "PERSON",
      "position": {
        "start": 11,
        "end": 16
      }
    },
    {
      "original": "kumar@example.com",
      "synthetic": "rajesh.kumar@example.com",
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

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| status | string | "success" or "error" |
| original_text | string | Original input text |
| anonymized_text | string | Text with PII replaced |
| replacements | array | Details of all replacements |
| entity_summary | object | Count of replaced entities by type |
| message | string | Human-readable message |

**Replacement Object Fields**:

| Field | Type | Description |
|-------|------|-------------|
| original | string | Original PII value |
| synthetic | string | Replacement synthetic value |
| entity_type | string | Type of entity |
| position | object | Start and end positions |

---

## Error Handling

### Error Response Format

All errors return a consistent format:

```json
{
  "status": "error",
  "error": "Error Type",
  "message": "Detailed error message"
}
```

### Common Error Codes

| Status Code | Error | Description |
|------------|-------|-------------|
| 400 | Validation Error | Invalid input parameters |
| 400 | Empty Text | Text field is empty or whitespace |
| 400 | Invalid Language | Unsupported language code |
| 500 | Internal Server Error | Unexpected server error |
| 500 | Detector Not Initialized | PII detector failed to load |
| 500 | Analyzer Failed | Error during analysis |

---

## Request/Response Examples

### Example 1: Complete Workflow

```bash
# Step 1: Check backend health
curl -X GET "http://localhost:8000/health"

# Step 2: Get supported entities
curl -X GET "http://localhost:8000/entities"

# Step 3: Analyze text
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Contact John at john@example.com"
  }'

# Step 4: Anonymize the detected PII
curl -X POST "http://localhost:8000/anonymize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Contact John at john@example.com",
    "entities": [
      {
        "entity_type": "PERSON",
        "start": 8,
        "end": 12,
        "score": 0.95,
        "text": "John"
      },
      {
        "entity_type": "EMAIL_ADDRESS",
        "start": 17,
        "end": 33,
        "score": 0.99,
        "text": "john@example.com"
      }
    ]
  }'
```

---

### Example 2: Complex Indian PII

**Request**:
```json
{
  "text": "My details: Name-Kumar, Aadhaar-1234 5678 9010, PAN-ABCDE1234F, Passport-A12345678, Mobile-9876543210",
  "language": "en"
}
```

**Response** (Analyze endpoint):
```json
{
  "status": "success",
  "detected_entities": [
    {
      "entity_type": "PERSON",
      "start": 22,
      "end": 27,
      "score": 0.85,
      "text": "Kumar"
    },
    {
      "entity_type": "AADHAAR",
      "start": 39,
      "end": 53,
      "score": 0.90,
      "text": "1234 5678 9010"
    },
    {
      "entity_type": "PAN",
      "start": 59,
      "end": 69,
      "score": 0.95,
      "text": "ABCDE1234F"
    },
    {
      "entity_type": "PASSPORT",
      "start": 80,
      "end": 89,
      "score": 0.92,
      "text": "A12345678"
    },
    {
      "entity_type": "MOBILE",
      "start": 99,
      "end": 109,
      "score": 0.90,
      "text": "9876543210"
    }
  ],
  "entity_count": 5,
  "message": "Analysis complete. Found 5 PII entities."
}
```

---

## Rate Limiting

Currently, the API has no rate limiting. For production, consider implementing:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/analyze")
@limiter.limit("100/minute")
async def analyze_pii(request: AnalyzeRequest):
    # Implementation
```

---

## Authentication

Currently, the API has no authentication. For production, add:

```python
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/analyze")
async def analyze_pii(request: AnalyzeRequest, credentials = Depends(security)):
    # Implementation
```

---

## Performance Notes

- **Maximum text size**: 10,000 characters
- **Analysis time**: ~500ms - 2s (depends on text length)
- **Anonymization time**: ~100ms - 500ms
- **Concurrent requests**: Limited by server resources

---

## CORS Configuration

The API includes CORS headers. For production, update:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)
```

---

## Interactive API Documentation

Access Swagger UI documentation at:
```
http://localhost:8000/docs
```

Access ReDoc documentation at:
```
http://localhost:8000/redoc
```

---

**Last Updated**: June 2, 2026
**API Version**: 1.0.0
