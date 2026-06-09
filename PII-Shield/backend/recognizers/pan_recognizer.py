"""
Custom Presidio Recognizer for Indian PAN (Permanent Account Number).
Format: AAAPL5055K
- First 5 characters: Uppercase letters
- Next 4 characters: Digits (0-9)
- 10th character: Uppercase letter
"""

import re
from presidio_analyzer import Pattern, PatternRecognizer
from typing import List, Optional


class PANRecognizer(PatternRecognizer):
    """
    Recognizer for Indian PAN (Permanent Account Number) using regex pattern matching.
    """

    PATTERNS = [
        Pattern("PAN_PATTERN", r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b", 0.9),
        Pattern("PAN_FLEXIBLE", r"[A-Z]{5}\d{4}[A-Z]", 0.85),
    ]

    CONTEXT = [
        "pan",
        "permanent account number",
        "tax id",
        "income tax",
        "pan card",
        "pan number",
    ]

    def __init__(
        self,
        patterns: Optional[List[Pattern]] = None,
        context: Optional[List[str]] = None,
        supported_language: str = "en",
        supported_entity: str = "PAN",
    ):
        """
        Initialize PAN recognizer.
        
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
            name="pan-recognizer",
        )

    def validate_result(self, pattern_text: str) -> bool:
        """
        Validate if the matched text is a valid PAN format.
        
        Args:
            pattern_text: Text matched by the pattern
            
        Returns:
            True if valid PAN format, False otherwise
        """
        if len(pattern_text) != 10:
            return False
        
        # Check pattern: 5 letters, 4 digits, 1 letter
        if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]$', pattern_text):
            return False
        
        return True
