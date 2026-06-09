"""
Custom Presidio Recognizer for Indian Passport Numbers.
Indian passport format: 1 letter + 8 digits or 2 letters + 7 digits (9 characters total)
Example: A12345678, AB1234567
"""

import re
from presidio_analyzer import Pattern, PatternRecognizer
from typing import List, Optional


class PassportRecognizer(PatternRecognizer):
    """
    Recognizer for Indian Passport numbers using regex pattern matching.
    """

    PATTERNS = [
        Pattern("PASSPORT_PATTERN", r"\b[A-Z]{1}\d{8}\b|\b[A-Z]{2}\d{7}\b", 0.9),
        Pattern("PASSPORT_FLEXIBLE", r"[A-Z]{1}\d{8}|[A-Z]{2}\d{7}", 0.85),
    ]

    CONTEXT = [
        "passport",
        "passport number",
        "passport id",
        "passport no",
        "travel document",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "en",
        supported_entity: str = "PASSPORT",
    ):
        """
        Initialize Passport recognizer.
        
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
            name="passport-recognizer",
        )

    def validate_result(self, pattern_text: str) -> bool:
        """
        Validate if the matched text is a valid Indian Passport number.
        
        Args:
            pattern_text: Text matched by the pattern
            
        Returns:
            True if valid passport format, False otherwise
        """
        if not re.match(r'^[A-Z]{1}\d{8}$|^[A-Z]{2}\d{7}$', pattern_text):
            return False
        
        if len(pattern_text) != 9:
            return False
        
        return True
