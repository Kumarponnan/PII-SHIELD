"""Quick backend verification script."""
import urllib.request
import json
import sys

BASE = "http://localhost:8000"

def test_health():
    req = urllib.request.urlopen(BASE + '/health')
    data = json.loads(req.read())
    print("Health:", data)
    return data['status'] == 'healthy'

def test_analyze():
    text = "My name is Rajesh Kumar. Aadhaar: 1234 5678 9010. Email: rajesh@gmail.com, Phone: +91 9876543210, PAN: ABCDE1234F, Passport: A12345678"
    payload = json.dumps({'text': text, 'language': 'en'}).encode()
    req = urllib.request.Request(
        BASE + '/analyze', 
        data=payload, 
        method='POST', 
        headers={'Content-Type': 'application/json'}
    )
    resp = urllib.request.urlopen(req)
    data = json.loads(resp.read())
    count = data['entity_count']
    print(f"Entities found: {count}")
    for e in data['detected_entities']:
        score = e['score']
        print(f"  {e['entity_type']}: {e['text']} (score: {score:.2f})")
    return count >= 5

def test_anonymize():
    text = "Call John at john@example.com"
    entities = [
        {"entity_type": "EMAIL_ADDRESS", "start": 13, "end": 29, "score": 0.99, "text": "john@example.com"}
    ]
    payload = json.dumps({'text': text, 'entities': entities, 'language': 'en'}).encode()
    req = urllib.request.Request(
        BASE + '/anonymize',
        data=payload,
        method='POST',
        headers={'Content-Type': 'application/json'}
    )
    resp = urllib.request.urlopen(req)
    data = json.loads(resp.read())
    print("Anonymized:", data['anonymized_text'])
    assert 'john@example.com' not in data['anonymized_text']
    return True

if __name__ == '__main__':
    passed = 0
    total = 3
    
    print("=== PII Shield Backend Verification ===\n")
    
    try:
        if test_health():
            print("PASS: /health\n")
            passed += 1
        else:
            print("FAIL: /health\n")
    except Exception as e:
        print(f"FAIL: /health - {e}\n")

    try:
        if test_analyze():
            print("PASS: /analyze\n")
            passed += 1
        else:
            print("FAIL: /analyze - insufficient entities\n")
    except Exception as e:
        print(f"FAIL: /analyze - {e}\n")
    
    try:
        if test_anonymize():
            print("PASS: /anonymize\n")
            passed += 1
        else:
            print("FAIL: /anonymize\n")
    except Exception as e:
        print(f"FAIL: /anonymize - {e}\n")
    
    print(f"\n=== Results: {passed}/{total} passed ===")
    sys.exit(0 if passed == total else 1)
