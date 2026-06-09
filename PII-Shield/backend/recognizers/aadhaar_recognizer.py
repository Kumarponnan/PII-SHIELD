"""
Custom Presidio Recognizer for Indian Aadhaar Numbers.
Aadhaar is a 12-digit unique identity number issued by UIDAI.
Format: XXXX XXXX XXXX (with spaces) or XXXXXXXXXXXX (without spaces)
"""

import re
from presidio_analyzer.recognizer_result import RecognizerResult
from presidio_analyzer import Pattern, PatternRecognizer
from typing import List, Optional


class AadhaarRecognizer(PatternRecognizer):
    """
    Recognizer for Indian Aadhaar numbers using regex pattern matching.
    """

    PATTERNS = [
        Pattern("AADHAAR_PATTERN", r"\b\d{4}\s?\d{4}\s?\d{4}\b", 0.7),
        Pattern("AADHAAR_STRICT", r"\b\d{12}\b", 0.9),
    ]

    CONTEXT = [
        "aadhaar",
        "uid",
        "unique id",
        "uidai",
        "national id",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "en",
        supported_entity: str = "AADHAAR",
    ):
        """
        Initialize Aadhaar recognizer.
        
        Args:
            patterns: List of regex patterns for matching
            context: List of context words
            supported_language: Language code
            supported_entity: Entity type to recognize
        """
        if patterns is None:
            patterns = self.PATTERNS
        if context is None:
            context = self.CONTEXT

        super().__init__(
            supported_entity=supported_entity,
            patterns=patterns,
            context=context,
            supported_language=supported_language,
            name="aadhaar-recognizer",
        )

    def validate_result(self, pattern_text: str) -> bool:
        """
        Validate if the matched text is a valid Aadhaar number.
        
        Args:
            pattern_text: Text matched by the pattern
            
        Returns:
            True if valid Aadhaar format, False otherwise
        """
        # Remove spaces
        aadhaar = re.sub(r'\s', '', pattern_text)
        
        # Check if it's 12 digits
        if len(aadhaar) != 12 or not aadhaar.isdigit():
            return False
        
        # Aadhaar validation: should not be all same digits
        if len(set(aadhaar)) == 1:
            return False
        
        return True
