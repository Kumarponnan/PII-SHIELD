import pytest
import base64
from fastapi.testclient import TestClient
from main import app

def test_root():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "PII Shield"
        assert "endpoints" in data

def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

def test_entities():
    with TestClient(app) as client:
        response = client.get("/entities")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "PERSON" in data["supported_entities"]

def test_analyze():
    with TestClient(app) as client:
        # Valid request
        payload = {
            "text": "My name is John Doe and my email is john.doe@example.com",
            "language": "en"
        }
        response = client.post("/analyze", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["entity_count"] >= 2
        
        # Check detected email
        entities = data["detected_entities"]
        email_ents = [e for e in entities if e["entity_type"] == "EMAIL_ADDRESS"]
        assert len(email_ents) > 0

        # Invalid request (whitespace-only text) - FastAPI returns 422 for Pydantic validation errors
        invalid_payload = {
            "text": "   ",
            "language": "en"
        }
        response = client.post("/analyze", json=invalid_payload)
        assert response.status_code == 422

def test_anonymize():
    with TestClient(app) as client:
        payload = {
            "text": "My email is john@example.com",
            "entities": [
                {
                    "entity_type": "EMAIL_ADDRESS",
                    "start": 12,
                    "end": 28,
                    "score": 1.0,
                    "text": "john@example.com"
                }
            ]
        }
        response = client.post("/anonymize", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "john@example.com" not in data["anonymized_text"]
        assert len(data["replacements"]) == 1
        assert data["replacements"][0]["original"] == "john@example.com"

def test_document_anonymize_text():
    with TestClient(app) as client:
        files = {"file": ("test.txt", b"My name is John. My Aadhaar is 1234 5678 9010.")}
        response = client.post("/document-anonymize", files=files)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "original_text" in data
        assert "anonymized_text" in data
        assert "file_base64" in data
        assert data["mimetype"] == "text/plain"
        assert data["filename"].startswith("anonymized_")
        
        # Verify base64 decode works
        decoded = base64.b64decode(data["file_base64"]).decode("utf-8")
        assert "John" not in decoded
