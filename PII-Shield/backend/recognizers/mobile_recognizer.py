"""
Custom Presidio Recognizer for Indian Mobile Numbers.
Format: +91 9876543210 or 09876543210 or 9876543210
Indian mobile numbers start with 6-9 and have 10 digits.
"""

import re
from presidio_analyzer import Pattern, PatternRecognizer
from typing import List, Optional


class MobileRecognizer(PatternRecognizer):
    """
    Recognizer for Indian mobile numbers using regex pattern matching.
    """

    PATTERNS = [
        Pattern("MOBILE_WITH_COUNTRY", r"\+91\s?[6-9]\d{9}\b", 0.9),
        Pattern("MOBILE_WITH_ZERO", r"\b0[6-9]\d{9}\b", 0.9),
        Pattern("MOBILE_WITHOUT_PREFIX", r"\b[6-9]\d{9}\b", 0.7),
    ]

    CONTEXT = [
        "phone",
        "mobile",
        "cell",
        "contact",
        "number",
        "telephone",
        "mobile number",
        "phone number",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "en",
        supported_entity: str = "MOBILE",
    ):
        """
        Initialize Mobile recognizer.
        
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
            name="mobile-recognizer",
        )

    def validate_result(self, pattern_text: str) -> bool:
        """
        Validate if the matched text is a valid Indian mobile number.
        
        Args:
            pattern_text: Text matched by the pattern
            
        Returns:
            True if valid mobile format, False otherwise
        """
        # Remove common separators
        mobile = re.sub(r'[\s\-\(\)]', '', pattern_text)
        mobile = mobile.replace('+91', '')
        mobile = mobile.lstrip('0')
        
        # Should be 10 digits after cleaning
        if len(mobile) != 10 or not mobile.isdigit():
            return False
        
        # First digit should be 6-9
        if mobile[0] not in '6789':
            return False
        
        # Should not be all same digits
        if len(set(mobile)) == 1:
            return False
        
        return True
