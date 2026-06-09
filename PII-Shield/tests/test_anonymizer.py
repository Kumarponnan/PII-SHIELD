"""
Test cases for PII Anonymizer Module

Tests for:
- Anonymization accuracy
- Consistency in replacements
- Synthetic value generation
- Mapping management
- Error handling
"""

import pytest
from anonymizer import PIIAnonymizer


class TestAnonymizerInitialization:
    """Test anonymizer initialization"""
    
    def test_initialization(self):
        """Test that anonymizer initializes without errors"""
        anonymizer = PIIAnonymizer()
        assert anonymizer is not None
        assert anonymizer.pii_mapping == {}
        assert anonymizer.entity_type_mapping == {}
    
    def test_initialization_with_seed(self):
        """Test initialization with seed for reproducibility"""
        anonymizer1 = PIIAnonymizer(seed=42)
        anonymizer2 = PIIAnonymizer(seed=42)
        
        assert anonymizer1 is not None
        assert anonymizer2 is not None


class TestBasicAnonymization:
    """Test basic anonymization functionality"""
    
    def setup_method(self):
        """Setup for each test"""
        self.anonymizer = PIIAnonymizer(seed=42)
    
    def test_person_anonymization(self):
        """Test person name anonymization"""
        text = "My name is John Smith"
        entities = [{
            "entity_type": "PERSON",
            "start": 11,
            "end": 21,
            "score": 0.95,
            "text": "John Smith"
        }]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert anonymized != text
        assert "John Smith" not in anonymized
        assert len(report["replacements"]) == 1
    
    def test_email_anonymization(self):
        """Test email anonymization"""
        text = "Contact john@example.com"
        entities = [{
            "entity_type": "EMAIL_ADDRESS",
            "start": 8,
            "end": 24,
            "score": 0.99,
            "text": "john@example.com"
        }]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert "john@example.com" not in anonymized
        assert "@example.com" in anonymized or "@" in anonymized
        assert len(report["replacements"]) == 1
    
    def test_phone_anonymization(self):
        """Test phone number anonymization"""
        text = "Call +91 9876543210"
        entities = [{
            "entity_type": "PHONE_NUMBER",
            "start": 5,
            "end": 19,
            "score": 0.95,
            "text": "+91 9876543210"
        }]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert "9876543210" not in anonymized
        assert len(report["replacements"]) == 1


class TestConsistency:
    """Test consistency in anonymization"""
    
    def setup_method(self):
        """Setup for each test"""
        self.anonymizer = PIIAnonymizer(seed=42)
    
    def test_same_pii_same_replacement(self):
        """Test that same PII gets same replacement"""
        # First occurrence
        text1 = "My name is John"
        entities1 = [{
            "entity_type": "PERSON",
            "start": 11,
            "end": 15,
            "score": 0.95,
            "text": "John"
        }]
        
        anon1, _ = self.anonymizer.anonymize(text1, entities1)
        replacement1 = self.anonymizer.pii_mapping["John"]
        
        # Second occurrence
        text2 = "John is here"
        entities2 = [{
            "entity_type": "PERSON",
            "start": 0,
            "end": 4,
            "score": 0.95,
            "text": "John"
        }]
        
        anon2, _ = self.anonymizer.anonymize(text2, entities2)
        replacement2 = self.anonymizer.pii_mapping["John"]
        
        assert replacement1 == replacement2
        assert replacement1 in anon2
    
    def test_multiple_occurrences_same_text(self):
        """Test multiple occurrences of same PII in one text"""
        text = "My name is John. Contact John today."
        entities = [
            {"entity_type": "PERSON", "start": 11, "end": 15, "score": 0.95, "text": "John"},
            {"entity_type": "PERSON", "start": 26, "end": 30, "score": 0.95, "text": "John"}
        ]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        # Both should be replaced with same value
        replaced_text = anonymized
        assert "John" not in replaced_text
        assert report["entity_summary"]["PERSON"] == 2


class TestMultipleEntities:
    """Test anonymization with multiple entities"""
    
    def setup_method(self):
        """Setup for each test"""
        self.anonymizer = PIIAnonymizer(seed=42)
    
    def test_multiple_different_entities(self):
        """Test anonymization of different entity types"""
        text = "John can be reached at john@example.com or +91 9876543210"
        entities = [
            {"entity_type": "PERSON", "start": 0, "end": 4, "score": 0.95, "text": "John"},
            {"entity_type": "EMAIL_ADDRESS", "start": 25, "end": 42, "score": 0.99, "text": "john@example.com"},
            {"entity_type": "PHONE_NUMBER", "start": 46, "end": 60, "score": 0.95, "text": "+91 9876543210"}
        ]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert len(report["replacements"]) == 3
        assert "John" not in anonymized
        assert "john@example.com" not in anonymized
        assert "9876543210" not in anonymized


class TestIndianPIIAnonymization:
    """Test anonymization of Indian-specific PII"""
    
    def setup_method(self):
        """Setup for each test"""
        self.anonymizer = PIIAnonymizer(seed=42)
    
    def test_aadhaar_anonymization(self):
        """Test Aadhaar anonymization"""
        text = "My Aadhaar is 1234 5678 9010"
        entities = [{
            "entity_type": "AADHAAR",
            "start": 13,
            "end": 28,
            "score": 0.90,
            "text": "1234 5678 9010"
        }]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert "1234 5678 9010" not in anonymized
        assert len(report["replacements"]) == 1
    
    def test_pan_anonymization(self):
        """Test PAN anonymization"""
        text = "My PAN is ABCDE1234F"
        entities = [{
            "entity_type": "PAN",
            "start": 10,
            "end": 20,
            "score": 0.95,
            "text": "ABCDE1234F"
        }]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert "ABCDE1234F" not in anonymized
        assert len(report["replacements"]) == 1
    
    def test_passport_anonymization(self):
        """Test Passport anonymization"""
        text = "Passport: A12345678"
        entities = [{
            "entity_type": "PASSPORT",
            "start": 10,
            "end": 19,
            "score": 0.92,
            "text": "A12345678"
        }]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert "A12345678" not in anonymized
        assert len(report["replacements"]) == 1


class TestSyntheticValueGeneration:
    """Test synthetic value generation"""
    
    def setup_method(self):
        """Setup for each test"""
        self.anonymizer = PIIAnonymizer(seed=42)
    
    def test_person_synthetic_valid(self):
        """Test that synthetic person names are valid"""
        synthetic = self.anonymizer._generate_synthetic("John", "PERSON")
        
        assert isinstance(synthetic, str)
        assert len(synthetic) > 0
    
    def test_email_synthetic_valid(self):
        """Test that synthetic emails are valid"""
        synthetic = self.anonymizer._generate_synthetic("john@test.com", "EMAIL_ADDRESS")
        
        assert isinstance(synthetic, str)
        assert "@" in synthetic
        assert "example.com" in synthetic
    
    def test_aadhaar_synthetic_valid(self):
        """Test that synthetic Aadhaar is valid format"""
        synthetic = self.anonymizer._generate_synthetic("1234 5678 9010", "AADHAAR")
        
        assert isinstance(synthetic, str)
        # Should have format like XXXX XXXX XXXX
        parts = synthetic.replace(" ", "")
        assert len(parts) == 12
        assert parts.isdigit()
    
    def test_pan_synthetic_valid(self):
        """Test that synthetic PAN is valid format"""
        synthetic = self.anonymizer._generate_synthetic("ABCDE1234F", "PAN")
        
        assert isinstance(synthetic, str)
        assert len(synthetic) == 10


class TestReportGeneration:
    """Test anonymization report generation"""
    
    def setup_method(self):
        """Setup for each test"""
        self.anonymizer = PIIAnonymizer(seed=42)
    
    def test_report_structure(self):
        """Test report has correct structure"""
        text = "John at john@example.com"
        entities = [
            {"entity_type": "PERSON", "start": 0, "end": 4, "score": 0.95, "text": "John"},
            {"entity_type": "EMAIL_ADDRESS", "start": 9, "end": 25, "score": 0.99, "text": "john@example.com"}
        ]
        
        anonymized, report = self.anonymizer.anonymize(text, entities)
        
        assert "original_text" in report
        assert "anonymized_text" in report
        assert "replacements" in report
        assert "entity_summary" in report
    
    def test_mapping_report(self):
        """Test mapping report generation"""
        text = "John at john@example.com"
        entities = [
            {"entity_type": "PERSON", "start": 0, "end": 4, "score": 0.95, "text": "John"},
            {"entity_type": "EMAIL_ADDRESS", "start": 9, "end": 25, "score": 0.99, "text": "john@example.com"}
        ]
        
        self.anonymizer.anonymize(text, entities)
        mapping_report = self.anonymizer.get_mapping_report()
        
        assert "total_mappings" in mapping_report
        assert "mappings_by_type" in mapping_report
        assert mapping_report["total_mappings"] >= 2


class TestResetMappings:
    """Test mapping reset functionality"""
    
    def setup_method(self):
        """Setup for each test"""
        self.anonymizer = PIIAnonymizer(seed=42)
    
    def test_reset_clears_mappings(self):
        """Test that reset clears all mappings"""
        text = "John at john@example.com"
        entities = [
            {"entity_type": "PERSON", "start": 0, "end": 4, "score": 0.95, "text": "John"},
            {"entity_type": "EMAIL_ADDRESS", "start": 9, "end": 25, "score": 0.99, "text": "john@example.com"}
        ]
        
        self.anonymizer.anonymize(text, entities)
        assert len(self.anonymizer.pii_mapping) > 0
        
        self.anonymizer.reset_mappings()
        assert len(self.anonymizer.pii_mapping) == 0
        assert len(self.anonymizer.entity_type_mapping) == 0


class TestDocumentInPlaceAnonymization:
    """Test cases for in-place document anonymization (DOCX & PDF)"""
    
    def setup_method(self):
        self.anonymizer = PIIAnonymizer(seed=42)
        
        # Create a mock detector
        class MockDetector:
            def analyze(self, text, language="en"):
                entities = []
                if "John Smith" in text:
                    idx = text.find("John Smith")
                    entities.append({
                        "entity_type": "PERSON",
                        "start": idx,
                        "end": idx + 10,
                        "text": "John Smith",
                        "score": 0.95
                    })
                if "john.smith@gmail.com" in text:
                    idx = text.find("john.smith@gmail.com")
                    entities.append({
                        "entity_type": "EMAIL_ADDRESS",
                        "start": idx,
                        "end": idx + 20,
                        "text": "john.smith@gmail.com",
                        "score": 0.99
                    })
                if "9876543210" in text:
                    idx = text.find("9876543210")
                    entities.append({
                        "entity_type": "PHONE_NUMBER",
                        "start": idx,
                        "end": idx + 10,
                        "text": "9876543210",
                        "score": 0.95
                    })
                return entities
                
        self.mock_detector = MockDetector()

    def test_docx_in_place_anonymization(self):
        """Test DOCX anonymization in-place"""
        from anonymizer import anonymize_docx_bytes, get_all_paragraphs
        import docx
        import io
        
        # 1. Create a dummy DOCX document with some PII
        doc = docx.Document()
        doc.add_paragraph("Hello, my name is John Smith.")
        doc.add_paragraph("You can contact me at john.smith@gmail.com or 9876543210.")
        
        bio = io.BytesIO()
        doc.save(bio)
        docx_bytes = bio.getvalue()
        
        # 2. Run the anonymizer
        anon_bytes, replacements, anon_text = anonymize_docx_bytes(
            docx_bytes, self.anonymizer, self.mock_detector
        )
        
        # 3. Verify outputs
        assert len(replacements) >= 1
        assert "John Smith" not in anon_text
        assert "john.smith@gmail.com" not in anon_text
        assert "9876543210" not in anon_text
        
        # Reload the doc to verify runs
        anon_doc = docx.Document(io.BytesIO(anon_bytes))
        paragraphs = get_all_paragraphs(anon_doc)
        text_content = "\n".join([p.text for p in paragraphs])
        assert "John Smith" not in text_content
        # python-docx may add empty default paragraphs; verify at least 2 non-empty paragraphs
        non_empty_paragraphs = [p for p in paragraphs if p.text.strip()]
        assert len(non_empty_paragraphs) >= 2

    def test_pdf_in_place_anonymization(self):
        """Test PDF anonymization in-place"""
        from anonymizer import anonymize_pdf_bytes, fitz
        if fitz is None:
            pytest.skip("PyMuPDF (fitz) is not installed")
            
        # 1. Create a simple PDF using PyMuPDF (fitz)
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((50, 50), "Hello, my name is John Smith.")
        page.insert_text((50, 80), "Contact: john.smith@gmail.com or 9876543210.")
        
        pdf_bytes = doc.write()
        doc.close()
        
        # 2. Run the anonymizer
        anon_bytes, replacements, anon_text = anonymize_pdf_bytes(
            pdf_bytes, self.anonymizer, self.mock_detector
        )
        
        # 3. Verify
        assert len(replacements) >= 1
        assert "John Smith" not in anon_text
        assert "john.smith@gmail.com" not in anon_text
        assert "9876543210" not in anon_text
        
        # Verify document still has 1 page
        anon_doc = fitz.open(stream=anon_bytes, filetype="pdf")
        assert len(anon_doc) == 1
        anon_doc.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
