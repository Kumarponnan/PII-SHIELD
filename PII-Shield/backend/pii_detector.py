"""
PII Detection Module using Microsoft Presidio and spaCy NER.

This module provides functionality to detect various types of Personally Identifiable Information (PII)
including:
- Person names
- Email addresses
- Phone numbers
- Locations
- Indian Aadhaar numbers
- Indian passport numbers
- Indian PAN numbers
- Indian mobile numbers
"""

import logging
from typing import List, Dict, Any, Optional
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider
import spacy

from recognizers.aadhaar_recognizer import AadhaarRecognizer
from recognizers.pan_recognizer import PANRecognizer
from recognizers.passport_recognizer import PassportRecognizer
from recognizers.mobile_recognizer import MobileRecognizer
from recognizers.indian_name_recognizer import IndianNameRecognizer
from recognizers.indian_location_recognizer import IndianLocationRecognizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Entity types that are prone to false positives and should be suppressed
SUPPRESSED_ENTITY_TYPES = {
    "UK_NHS",            # Matches Indian phone numbers - false positive
    "IN_PAN",            # Duplicate of our custom PAN recognizer
    "SG_NRIC_FIN",       # Singapore ID - irrelevant for this use case
    "AU_TFN",            # Australian Tax File Number
    "AU_ABN",            # Australian Business Number
    "AU_ACN",            # Australian Company Number
    "AU_MEDICARE",       # Australian Medicare
    "ITIN",              # US Individual Taxpayer Identification Number
    "US_DRIVER_LICENSE", # US Driver License - low accuracy
    "US_BANK_NUMBER",    # Low precision
    "MEDICAL_LICENSE",   # Often false positive
}

# Minimum confidence score thresholds per entity type
# Note: Indian custom recognizers use 0.70+ so these thresholds are permissive
ENTITY_CONFIDENCE_THRESHOLDS = {
    "PERSON": 0.50,       # Lowered — Indian name recognizer uses 0.75 baseline
    "LOCATION": 0.50,     # Lowered — Indian location recognizer uses 0.72 baseline
    "ORGANIZATION": 0.65,
    "EMAIL_ADDRESS": 0.80,
    "PHONE_NUMBER": 0.50,
    "MOBILE": 0.65,
    "AADHAAR": 0.70,
    "PAN": 0.85,
    "PASSPORT": 0.85,
    "CREDIT_CARD": 0.80,
    "IP_ADDRESS": 0.80,
    "URL": 0.80,
    "DEFAULT": 0.50,
}

# Entity type priority for resolving overlapping detections (higher = preferred)
ENTITY_PRIORITY = {
    "AADHAAR": 100,
    "PAN": 100,
    "PASSPORT": 100,
    "MOBILE": 90,
    "EMAIL_ADDRESS": 95,
    "PHONE_NUMBER": 80,
    "PERSON": 75,
    "CREDIT_CARD": 85,
    "IP_ADDRESS": 85,
    "LOCATION": 60,
    "ORGANIZATION": 55,
    "URL": 50,
    "DEFAULT": 40,
}


class PIIDetector:
    """
    Detects Personally Identifiable Information (PII) in text using a hybrid approach
    combining Microsoft Presidio Analyzer with custom recognizers for Indian-specific PII.
    """

    def __init__(self):
        """
        Initialize the PII detector with Presidio engine and custom recognizers.
        Loads spaCy NLP model for Named Entity Recognition.
        """
        logger.info("Initializing PII Detector...")
        
        try:
            import os
            from pathlib import Path
            
            # Locate the custom model path (ml/model-best)
            backend_dir = Path(__file__).parent.resolve()
            model_path = backend_dir.parent / "ml" / "model-best"
            
            if model_path.exists():
                model_name = str(model_path)
                logger.info(f"Custom spaCy model found at: {model_name}. Integrating as engine model.")
            else:
                model_name = "en_core_web_sm"
                logger.info(f"Custom model not found at {model_path}. Using baseline model: {model_name}")

            # Initialize NLP engine provider for Presidio
            configuration = {
                "nlp_engine_name": "spacy",
                "models": [
                    {"lang_code": "en", "model_name": model_name}
                ],
            }
            nlp_provider = NlpEngineProvider(nlp_configuration=configuration)
            nlp_engine = nlp_provider.create_engine()
            
            # Initialize Presidio Analyzer Engine
            self.analyzer = AnalyzerEngine(nlp_engine=nlp_engine)
            
            # Add custom recognizers for Indian-specific PII
            self._add_custom_recognizers()
            
            # Load spaCy model
            try:
                self.nlp = spacy.load(model_name)
            except OSError:
                if model_name == "en_core_web_sm":
                    logger.warning("spaCy model not found. Attempting to download...")
                    import subprocess
                    subprocess.check_call(["python", "-m", "spacy", "download", "en_core_web_sm"])
                    self.nlp = spacy.load("en_core_web_sm")
                else:
                    logger.error(f"Failed to load custom model from: {model_name}")
                    raise
            
            logger.info("PII Detector initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing PII Detector: {str(e)}")
            raise

    def _add_custom_recognizers(self):
        """
        Add custom recognizers for Indian-specific PII to the analyzer.
        Registers in priority order: structural PII first, then NER-based.
        """
        try:
            # Structural/regex recognizers (high precision)
            aadhaar_recognizer = AadhaarRecognizer()
            pan_recognizer = PANRecognizer()
            passport_recognizer = PassportRecognizer()
            mobile_recognizer = MobileRecognizer()

            # Indian NLP recognizers (curated wordlist-based)
            indian_name_recognizer = IndianNameRecognizer()
            indian_location_recognizer = IndianLocationRecognizer()

            self.analyzer.registry.add_recognizer(aadhaar_recognizer)
            self.analyzer.registry.add_recognizer(pan_recognizer)
            self.analyzer.registry.add_recognizer(passport_recognizer)
            self.analyzer.registry.add_recognizer(mobile_recognizer)
            self.analyzer.registry.add_recognizer(indian_name_recognizer)
            self.analyzer.registry.add_recognizer(indian_location_recognizer)

            logger.info("Custom recognizers registered: Aadhaar, PAN, Passport, Mobile, IndianName, IndianLocation")
        except Exception as e:
            logger.error(f"Error adding custom recognizers: {str(e)}")
            raise

    def analyze(self, text: str, language: str = "en") -> List[Dict[str, Any]]:
        """
        Analyze text for PII using Presidio analyzer and custom recognizers.

        Args:
            text: Text to analyze
            language: Language code (default: "en")

        Returns:
            List of detected entities with their positions and confidence scores
        """
        try:
            # Use Presidio analyzer
            results = self.analyzer.analyze(text=text, language=language)
            
            # Convert to dict format, filtering suppressed types and low-confidence
            detected_entities = []
            for result in results:
                # Skip suppressed entity types (known false positives)
                if result.entity_type in SUPPRESSED_ENTITY_TYPES:
                    continue
                
                # Apply confidence threshold
                threshold = ENTITY_CONFIDENCE_THRESHOLDS.get(
                    result.entity_type,
                    ENTITY_CONFIDENCE_THRESHOLDS["DEFAULT"]
                )
                if result.score < threshold:
                    continue
                
                entity_dict = {
                    "entity_type": result.entity_type,
                    "start": result.start,
                    "end": result.end,
                    "score": result.score,
                    "text": text[result.start:result.end]
                }
                detected_entities.append(entity_dict)
            
            # Enhance with spaCy NER for additional context
            spacy_entities = self._enhance_with_spacy(text)
            
            # Merge and deduplicate results
            all_entities = detected_entities + spacy_entities
            all_entities = self._deduplicate_entities(all_entities)
            
            # Post-processing: remove remaining false positives
            all_entities = self._post_filter(text, all_entities)
            
            logger.info(f"Detected {len(all_entities)} PII entities")
            return all_entities
            
        except Exception as e:
            logger.error(f"Error during analysis: {str(e)}")
            raise

    def _enhance_with_spacy(self, text: str) -> List[Dict[str, Any]]:
        """
        Enhance detection with spaCy NER for better entity recognition.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of additional detected entities
        """
        try:
            doc = self.nlp(text)
            spacy_entities = []
            
            for ent in doc.ents:
                # Map spaCy entity types to PII types
                # LOC = non-GPE locations (mountains, rivers, etc.)
                # GPE = geo-political entities (cities, states, countries)
                # FAC = facilities (buildings, airports)
                entity_mapping = {
                    "PERSON": "PERSON",
                    "GPE": "LOCATION",
                    "LOC": "LOCATION",
                    "FAC": "LOCATION",
                    "ORG": "ORGANIZATION",
                }

                if ent.label_ in entity_mapping:
                    entity_dict = {
                        "entity_type": entity_mapping[ent.label_],
                        "start": ent.start_char,
                        "end": ent.end_char,
                        "score": 0.75,
                        "text": ent.text,
                        "source": "spacy"
                    }
                    spacy_entities.append(entity_dict)
                    logger.debug(f"spaCy entity: {ent.label_} → {entity_mapping[ent.label_]} | '{ent.text}'")
            
            return spacy_entities
        except Exception as e:
            logger.error(f"Error in spaCy enhancement: {str(e)}")
            return []

    def _deduplicate_entities(self, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate and overlapping entities, preferring higher-priority types
        and higher confidence scores.
        
        Args:
            entities: List of detected entities
            
        Returns:
            Deduplicated list of entities without overlaps
        """
        if not entities:
            return []
        
        # Sort by priority (desc), then score (desc), then span length (desc)
        def sort_key(e):
            priority = ENTITY_PRIORITY.get(e["entity_type"], ENTITY_PRIORITY["DEFAULT"])
            return (priority, e["score"], e["end"] - e["start"])
        
        sorted_entities = sorted(entities, key=sort_key, reverse=True)
        
        seen_spans = []
        final_entities = []
        
        for entity in sorted_entities:
            e_start = entity["start"]
            e_end = entity["end"]
            
            # Check for overlap with already-added entities
            overlaps = False
            for s_start, s_end in seen_spans:
                # Check if spans overlap
                if e_start < s_end and e_end > s_start:
                    overlaps = True
                    break
            
            if not overlaps:
                seen_spans.append((e_start, e_end))
                final_entities.append(entity)
        
        return final_entities

    def _post_filter(self, text: str, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Post-processing filter to remove remaining false positives.
        
        Args:
            text: Original text
            entities: List of detected entities
            
        Returns:
            Filtered list of entities
        """
        filtered = []
        email_spans = [(e["start"], e["end"]) for e in entities if e["entity_type"] == "EMAIL_ADDRESS"]
        
        for entity in entities:
            etype = entity["entity_type"]
            estart = entity["start"]
            eend = entity["end"]
            etext = entity["text"]
            
            # Remove URL detections that are part of an email address
            if etype == "URL":
                is_email_part = any(
                    estart >= es and eend <= ee for es, ee in email_spans
                ) or any(
                    estart <= es and eend >= ee for es, ee in email_spans
                )
                if is_email_part:
                    continue
                # Also skip if URL is a short bare domain (e.g., 'gmail.com', 'yahoo.com')
                if len(etext) < 12 and '/' not in etext and etext.count('.') == 1:
                    continue
            
            # Remove ORGANIZATION that is a known PII abbreviation or placeholder
            if etype == "ORGANIZATION" and etext.upper() in {
                "PAN", "PIN", "ID", "UID", "OTP", "DOB", "DOJ", "DL", "VIN", "SSN"
            }:
                continue
            
            filtered.append(entity)
        
        return filtered

    def get_supported_entities(self) -> List[str]:
        """
        Get list of supported entity types for detection.
        
        Returns:
            List of supported entity types
        """
        supported = [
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
            "ORGANIZATION",
        ]
        return supported
