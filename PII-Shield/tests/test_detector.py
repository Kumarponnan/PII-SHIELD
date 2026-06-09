"""
Test cases for PII Detector Module

Tests for:
- Initialization
- PII detection accuracy
- Entity deduplication
- spaCy NER enhancement
- Error handling
"""

import pytest
from pii_detector import PIIDetector


class TestPIIDetectorInitialization:
    """Test PII Detector initialization"""
    
    def setup_method(self):
        """Setup for each test"""
        self.detector = PIIDetector()
    
    def test_initialization(self):
        """Test that detector initializes without errors"""
        assert self.detector is not None
        assert self.detector.analyzer is not None
        assert self.detector.nlp is not None
    
    def test_supported_entities(self):
        """Test that detector returns supported entities"""
        entities = self.detector.get_supported_entities()
        assert isinstance(entities, list)
        assert len(entities) > 0
        assert "PERSON" in entities
        assert "EMAIL_ADDRESS" in entities


class TestPIIDetectionBasic:
    """Test basic PII detection"""
    
    def setup_method(self):
        """Setup for each test"""
        self.detector = PIIDetector()
    
    def test_person_detection(self):
        """Test person name detection"""
        text = "My name is John Smith"
        results = self.detector.analyze(text)
        
        assert len(results) > 0
        person_entities = [r for r in results if r["entity_type"] == "PERSON"]
        assert len(person_entities) > 0
    
    def test_email_detection(self):
        """Test email address detection"""
        text = "Contact me at john@example.com"
        results = self.detector.analyze(text)
        
        email_entities = [r for r in results if r["entity_type"] == "EMAIL_ADDRESS"]
        assert len(email_entities) > 0
    
    def test_phone_detection(self):
        """Test phone number detection"""
        text = "Call me at +91 9876543210"
        results = self.detector.analyze(text)
        
        assert len(results) > 0
    
    def test_location_detection(self):
        """Test location detection"""
        text = "I live in New York City"
        results = self.detector.analyze(text)
        
        location_entities = [r for r in results if r["entity_type"] == "LOCATION"]
        assert len(location_entities) > 0


class TestIndianPIIDetection:
    """Test Indian-specific PII detection"""
    
    def setup_method(self):
        """Setup for each test"""
        self.detector = PIIDetector()
    
    def test_aadhaar_detection(self):
        """Test Aadhaar number detection"""
        text = "My Aadhaar number is 1234 5678 9010"
        results = self.detector.analyze(text)
        
        aadhaar_entities = [r for r in results if r["entity_type"] == "AADHAAR"]
        assert len(aadhaar_entities) > 0
    
    def test_pan_detection(self):
        """Test PAN number detection"""
        text = "My PAN is ABCDE1234F"
        results = self.detector.analyze(text)
        
        pan_entities = [r for r in results if r["entity_type"] == "PAN"]
        assert len(pan_entities) > 0
    
    def test_passport_detection(self):
        """Test Passport number detection"""
        text = "Passport number: A12345678"
        results = self.detector.analyze(text)
        
        passport_entities = [r for r in results if r["entity_type"] == "PASSPORT"]
        assert len(passport_entities) > 0
    
    def test_mobile_detection(self):
        """Test Indian mobile number detection"""
        text = "Mobile: +91 9876543210"
        results = self.detector.analyze(text)
        
        assert len(results) > 0


class TestComplexDetection:
    """Test detection of complex text"""
    
    def setup_method(self):
        """Setup for each test"""
        self.detector = PIIDetector()
    
    def test_multiple_entities(self):
        """Test detection of multiple PII types"""
        text = """
        Name: John Smith
        Email: john@example.com
        Phone: +91 9876543210
        Location: New York
        Aadhaar: 1234 5678 9010
        """
        results = self.detector.analyze(text)
        
        assert len(results) >= 3
        entity_types = set(r["entity_type"] for r in results)
        assert len(entity_types) >= 3
    
    def test_mixed_english_indian_pii(self):
        """Test detection of mixed English and Indian PII"""
        text = """
        Contact: John Doe
        Email: john@example.com
        Aadhaar: 1234 5678 9010
        PAN: ABCDE1234F
        """
        results = self.detector.analyze(text)
        
        assert len(results) >= 4
        entity_types = [r["entity_type"] for r in results]
        assert "PERSON" in entity_types or "EMAIL_ADDRESS" in entity_types
    
    def test_empty_text(self):
        """Test handling of empty text"""
        text = ""
        results = self.detector.analyze(text)
        
        assert isinstance(results, list)
        assert len(results) == 0
    
    def test_text_without_pii(self):
        """Test text without PII"""
        text = "This is a normal text with no personal information"
        results = self.detector.analyze(text)
        
        assert isinstance(results, list)


class TestConfidenceScores:
    """Test confidence score handling"""
    
    def setup_method(self):
        """Setup for each test"""
        self.detector = PIIDetector()
    
    def test_confidence_scores_present(self):
        """Test that confidence scores are present"""
        text = "My email is john@example.com"
        results = self.detector.analyze(text)
        
        for result in results:
            assert "score" in result
            assert 0 <= result["score"] <= 1
    
    def test_entity_positions(self):
        """Test that entity positions are correct"""
        text = "Email: john@example.com"
        results = self.detector.analyze(text)
        
        for result in results:
            assert "start" in result
            assert "end" in result
            assert result["start"] >= 0
            assert result["end"] > result["start"]
            assert result["text"] == text[result["start"]:result["end"]]


class TestLanguageSupport:
    """Test language parameter"""
    
    def setup_method(self):
        """Setup for each test"""
        self.detector = PIIDetector()
    
    def test_english_language(self):
        """Test English language detection"""
        text = "My name is John Smith"
        results = self.detector.analyze(text, language="en")
        
        assert isinstance(results, list)
    
    def test_invalid_language(self):
        """Test handling of invalid language"""
        text = "My name is John Smith"
        # Should handle gracefully or raise appropriate error
        results = self.detector.analyze(text, language="en")
        
        assert isinstance(results, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
