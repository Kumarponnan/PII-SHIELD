# PII Shield - Usage Examples

## Real-World Usage Scenarios

This document provides practical examples of how to use PII Shield in various scenarios.

---

## Table of Contents

1. [Basic Usage](#basic-usage)
2. [Multiple PII Types](#multiple-pii-types)
3. [Indian PII Specific](#indian-pii-specific)
4. [Consistency Demonstration](#consistency-demonstration)
5. [Error Handling](#error-handling)
6. [Integration Examples](#integration-examples)
7. [Advanced Scenarios](#advanced-scenarios)

---

## Basic Usage

### Scenario 1: Simple Contact Information

**Use Case**: User fills in a contact form with name and email

**Original Text**:
```
Name: Alice Johnson
Email: alice.johnson@company.com
```

**Step 1: Analyze**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Name: Alice Johnson\nEmail: alice.johnson@company.com"
  }'
```

**Response**:
```json
{
  "status": "success",
  "detected_entities": [
    {
      "entity_type": "PERSON",
      "start": 6,
      "end": 19,
      "score": 0.97,
      "text": "Alice Johnson"
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "start": 27,
      "end": 52,
      "score": 0.99,
      "text": "alice.johnson@company.com"
    }
  ],
  "entity_count": 2
}
```

**Step 2: Anonymize**
```bash
curl -X POST "http://localhost:8000/anonymize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Name: Alice Johnson\nEmail: alice.johnson@company.com",
    "entities": [
      {
        "entity_type": "PERSON",
        "start": 6,
        "end": 19,
        "score": 0.97,
        "text": "Alice Johnson"
      },
      {
        "entity_type": "EMAIL_ADDRESS",
        "start": 27,
        "end": 52,
        "score": 0.99,
        "text": "alice.johnson@company.com"
      }
    ]
  }'
```

**Result**:
```
Name: Priya Reddy
Email: priya.reddy@example.com
```

---

## Multiple PII Types

### Scenario 2: Complete User Profile

**Use Case**: User submits comprehensive profile with multiple data types

**Original Text**:
```
Profile Information:
Full Name: Robert Michael Brown
Email: robert.brown@email.com
Phone: +1 (555) 123-4567
Website: www.robertbrown.com
Office Location: San Francisco, California
Company: Tech Innovations Inc
```

**Analysis Result**:
```json
{
  "status": "success",
  "detected_entities": [
    {
      "entity_type": "PERSON",
      "text": "Robert Michael Brown",
      "score": 0.98
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "text": "robert.brown@email.com",
      "score": 0.99
    },
    {
      "entity_type": "PHONE_NUMBER",
      "text": "+1 (555) 123-4567",
      "score": 0.95
    },
    {
      "entity_type": "URL",
      "text": "www.robertbrown.com",
      "score": 0.90
    },
    {
      "entity_type": "LOCATION",
      "text": "San Francisco, California",
      "score": 0.92
    },
    {
      "entity_type": "ORGANIZATION",
      "text": "Tech Innovations Inc",
      "score": 0.88
    }
  ],
  "entity_count": 6
}
```

**Anonymized Result**:
```
Profile Information:
Full Name: Deepak Sharma
Email: deepak.sharma@example.com
Phone: +91 8765432109
Website: www.vikashpatel.com
Office Location: Mumbai, India
Company: Digital Solutions Ltd
```

---

## Indian PII Specific

### Scenario 3: Indian Government IDs

**Use Case**: KYC (Know Your Customer) form submission with Indian documents

**Original Text**:
```
Please provide your identification details:

Aadhar Number: 4567 8901 2345
PAN Card: ABCDE5678F
Passport Number: G1234567
Driving License: DL-0120221234567

Contact: +91 9123456789
Email: customer@example.com
```

**Analysis Result**:
```json
{
  "status": "success",
  "detected_entities": [
    {
      "entity_type": "AADHAAR",
      "text": "4567 8901 2345",
      "score": 0.92
    },
    {
      "entity_type": "PAN",
      "text": "ABCDE5678F",
      "score": 0.96
    },
    {
      "entity_type": "PASSPORT",
      "text": "G1234567",
      "score": 0.91
    },
    {
      "entity_type": "MOBILE",
      "text": "+91 9123456789",
      "score": 0.93
    },
    {
      "entity_type": "EMAIL_ADDRESS",
      "text": "customer@example.com",
      "score": 0.99
    }
  ],
  "entity_count": 5
}
```

**Anonymized Result**:
```
Please provide your identification details:

Aadhar Number: 2891 3456 7012
PAN Card: XYZ123456A
Passport Number: H7654321
Driving License: DL-0120221234567

Contact: +91 7654321098
Email: newuser.sharma@example.com
```

---

### Scenario 4: Medical Information (Indian Context)

**Original Text**:
```
Patient: Dr. Amit Mishra
Patient ID: 1234567890
Phone: 9876543210
Aadhar: 1111 2222 3333

Prescription:
Issued by: Dr. Rajesh Kumar
License: MCIREG/2015/12345
Date: 2024-06-02
```

**Anonymized Result**:
```
Patient: Dr. Priya Desai
Patient ID: 9876543210
Phone: 8765432109
Aadhar: 5555 6666 7777

Prescription:
Issued by: Dr. Vikram Patel
License: MCIREG/2020/54321
Date: 2024-06-02
```

---

## Consistency Demonstration

### Scenario 5: Same Person Multiple Occurrences

**Important**: When the same PII appears multiple times, it's replaced with the SAME synthetic value consistently.

**Original Text**:
```
Dear Kumar,

I hope this email finds you well. Kumar, your account has been created.

Best regards,
Kumar Support Team
Contact Kumar at: kumar@example.com
```

**Analysis**:
- "Kumar" appears 3 times
- "kumar@example.com" appears 1 time

**Anonymized Result**:
```
Dear Arjun,

I hope this email finds you well. Arjun, your account has been created.

Best regards,
Arjun Support Team
Contact Arjun at: arjun.sharma@example.com
```

**Note**: 
- All 3 occurrences of "Kumar" → "Arjun" (consistent)
- "kumar@example.com" → "arjun.sharma@example.com" (consistent with person name)

---

## Error Handling

### Scenario 6: Invalid Input Handling

**Error Case 1: Empty Text**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"text": ""}'
```

**Response**:
```json
{
  "status": "error",
  "error": "Validation Error",
  "message": "Text cannot be empty or whitespace only"
}
```

---

**Error Case 2: Text Too Long**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"text": "' + 'a'*15000 + '"}'
```

**Response**:
```json
{
  "status": "error",
  "error": "Validation Error",
  "message": "Ensure this value has at most 10000 characters."
}
```

---

**Error Case 3: Invalid JSON**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{invalid json}'
```

**Response**:
```json
{
  "detail": "Invalid request"
}
```

---

## Integration Examples

### Scenario 7: Python Integration

**Use Case**: Using PII Shield in a Python application

```python
import requests
import json

class PIIShieldClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def analyze(self, text, language="en"):
        """Analyze text for PII"""
        response = requests.post(
            f"{self.base_url}/analyze",
            json={"text": text, "language": language}
        )
        return response.json()
    
    def anonymize(self, text, entities, language="en"):
        """Anonymize detected PII"""
        response = requests.post(
            f"{self.base_url}/anonymize",
            json={
                "text": text,
                "entities": entities,
                "language": language
            }
        )
        return response.json()
    
    def analyze_and_anonymize(self, text):
        """Analyze and then anonymize in one workflow"""
        # Step 1: Analyze
        analysis = self.analyze(text)
        if analysis["status"] != "success":
            return None
        
        # Step 2: Anonymize
        result = self.anonymize(text, analysis["detected_entities"])
        return result

# Usage
client = PIIShieldClient()
result = client.analyze_and_anonymize(
    "My name is John and email is john@example.com"
)
print(result["anonymized_text"])
# Output: My name is Rajesh and email is rajesh@example.com
```

---

### Scenario 8: JavaScript/Node.js Integration

```javascript
// PII Shield API Client
class PIIShieldClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl;
    }
    
    async analyze(text, language = 'en') {
        const response = await fetch(`${this.baseUrl}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, language })
        });
        return await response.json();
    }
    
    async anonymize(text, entities, language = 'en') {
        const response = await fetch(`${this.baseUrl}/anonymize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, entities, language })
        });
        return await response.json();
    }
    
    async analyzeAndAnonymize(text) {
        const analysis = await this.analyze(text);
        if (analysis.status !== 'success') return null;
        
        return await this.anonymize(text, analysis.detected_entities);
    }
}

// Usage
const client = new PIIShieldClient();
const result = await client.analyzeAndAnonymize(
    'Contact John at john@example.com'
);
console.log(result.anonymized_text);
// Output: Contact Rajesh at rajesh@example.com
```

---

## Advanced Scenarios

### Scenario 9: Batch Processing

**Use Case**: Process multiple texts and anonymize all

```python
def batch_anonymize(client, texts):
    """Process multiple texts"""
    results = []
    
    for i, text in enumerate(texts, 1):
        print(f"Processing text {i}/{len(texts)}...")
        
        # Analyze
        analysis = client.analyze(text)
        
        if analysis["status"] != "success":
            results.append({
                "original": text,
                "error": analysis.get("message")
            })
            continue
        
        # Anonymize
        anonymization = client.anonymize(text, analysis["detected_entities"])
        
        results.append({
            "original": text,
            "anonymized": anonymization["anonymized_text"],
            "entities_found": len(analysis["detected_entities"])
        })
    
    return results

# Usage
texts = [
    "John Smith: john@example.com",
    "Contact Alice at alice@test.com",
    "Call +91 9876543210 for more info"
]

results = batch_anonymize(client, texts)
for result in results:
    print(f"Original: {result['original']}")
    print(f"Anonymized: {result['anonymized']}")
    print("---")
```

---

### Scenario 10: Form Submission Handler

**Use Case**: Web form submission with automatic PII protection

```python
from fastapi import FastAPI, Form
import requests

app = FastAPI()
pii_client = PIIShieldClient()

@app.post("/submit-form")
async def submit_form(name: str = Form(...), email: str = Form(...)):
    """Handle form submission with PII protection"""
    
    # Combine fields
    text = f"Name: {name}\nEmail: {email}"
    
    # Analyze for PII
    analysis = pii_client.analyze(text)
    
    # If PII detected, anonymize before saving
    if analysis["detected_entities"]:
        anonymized = pii_client.anonymize(text, analysis["detected_entities"])
        # Save anonymized data instead
        save_to_database(anonymized["anonymized_text"])
    else:
        # No PII detected, save as is
        save_to_database(text)
    
    return {
        "status": "success",
        "pii_detected": len(analysis["detected_entities"]),
        "saved": True
    }
```

---

### Scenario 11: Custom Confidence Threshold

**Use Case**: Only redact high-confidence PII (>0.9)

```python
def anonymize_high_confidence(client, text, threshold=0.9):
    """Anonymize only high-confidence PII"""
    
    analysis = client.analyze(text)
    
    # Filter entities by confidence
    high_confidence = [
        e for e in analysis["detected_entities"]
        if e["score"] >= threshold
    ]
    
    if not high_confidence:
        return text  # No high-confidence PII
    
    # Anonymize only high-confidence entities
    result = client.anonymize(text, high_confidence)
    return result["anonymized_text"]

# Usage
high_conf_anonymized = anonymize_high_confidence(
    client,
    "My name is John and email is john@example.com"
)
```

---

### Scenario 12: Logging and Monitoring

```python
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_with_logging(client, text):
    """Analyze with detailed logging"""
    
    logger.info(f"Starting analysis of {len(text)} characters")
    
    try:
        analysis = client.analyze(text)
        
        logger.info(
            f"Found {len(analysis['detected_entities'])} PII entities: "
            f"{analysis.get('message')}"
        )
        
        # Log entity summary
        entity_summary = {}
        for entity in analysis['detected_entities']:
            entity_type = entity['entity_type']
            entity_summary[entity_type] = entity_summary.get(entity_type, 0) + 1
        
        logger.info(f"Entity summary: {entity_summary}")
        
        return analysis
        
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        raise

# Usage
result = analyze_with_logging(client, "John at john@example.com")
```

---

## Performance Tips

1. **Batch Processing**: Analyze multiple texts together for efficiency
2. **Caching**: Cache analysis results for identical texts
3. **Timeout**: Set appropriate timeout for API calls (5-10 seconds)
4. **Connection Pooling**: Use connection pooling for multiple requests

```python
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def create_session():
    """Create requests session with retry strategy"""
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=0.5)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    return session

session = create_session()
response = session.post("http://localhost:8000/analyze", json={"text": "..."})
```

---

**Last Updated**: June 2, 2026
**Version**: 1.0.0
