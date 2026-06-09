import pytest
from recognizers.aadhaar_recognizer import AadhaarRecognizer
from recognizers.pan_recognizer import PANRecognizer
from recognizers.passport_recognizer import PassportRecognizer
from recognizers.mobile_recognizer import MobileRecognizer

class TestAadhaarRecognizer:
    def setup_method(self):
        self.recognizer = AadhaarRecognizer()

    def test_valid_aadhaar(self):
        assert self.recognizer.validate_result("1234 5678 9010") is True
        assert self.recognizer.validate_result("987654321012") is True
        assert self.recognizer.validate_result("5678 1234 9012") is True

    def test_invalid_aadhaar_same_digits(self):
        assert self.recognizer.validate_result("1111 1111 1111") is False
        assert self.recognizer.validate_result("999999999999") is False

    def test_invalid_aadhaar_length(self):
        assert self.recognizer.validate_result("1234 5678 901") is False  # 11 digits
        assert self.recognizer.validate_result("1234 5678 9012 3") is False  # 13 digits

    def test_invalid_aadhaar_non_digits(self):
        assert self.recognizer.validate_result("1234 5678 90ab") is False
        assert self.recognizer.validate_result("abcd efgh ijkl") is False


class TestPANRecognizer:
    def setup_method(self):
        self.recognizer = PANRecognizer()

    def test_valid_pan(self):
        assert self.recognizer.validate_result("ABCDE1234F") is True
        assert self.recognizer.validate_result("XYZAB5678C") is True

    def test_invalid_pan_format(self):
        assert self.recognizer.validate_result("ABCDE12345") is False  # Last char digit
        assert self.recognizer.validate_result("ABCD12345F") is False  # 4 letters instead of 5
        assert self.recognizer.validate_result("ABCDEF123A") is False  # 6 letters instead of 5
        assert self.recognizer.validate_result("ABCDE123F") is False   # 3 digits instead of 4
        assert self.recognizer.validate_result("abcde1234f") is False   # Lowercase (not matching strict regex)


class TestPassportRecognizer:
    def setup_method(self):
        self.recognizer = PassportRecognizer()

    def test_valid_passport(self):
        assert self.recognizer.validate_result("A12345678") is True
        assert self.recognizer.validate_result("AB1234567") is True

    def test_invalid_passport_format(self):
        assert self.recognizer.validate_result("A1234567") is False   # Only 7 chars total (should be 8 or 9)
        assert self.recognizer.validate_result("ABC1234567") is False # 3 letters at start
        assert self.recognizer.validate_result("123456789") is False  # No letters
        assert self.recognizer.validate_result("A123456789") is False # 9 digits (too long)


class TestMobileRecognizer:
    def setup_method(self):
        self.recognizer = MobileRecognizer()

    def test_valid_mobile(self):
        assert self.recognizer.validate_result("9876543210") is True
        assert self.recognizer.validate_result("+91 9876543210") is True
        assert self.recognizer.validate_result("09876543210") is True
        assert self.recognizer.validate_result("+91-8888888881") is True

    def test_invalid_mobile_digits(self):
        assert self.recognizer.validate_result("5678901234") is False  # Doesn't start with 6-9
        assert self.recognizer.validate_result("987654321") is False   # Too short
        assert self.recognizer.validate_result("98765432101") is False # Too long

    def test_invalid_mobile_same_digits(self):
        assert self.recognizer.validate_result("9999999999") is False
        assert self.recognizer.validate_result("+91 8888888888") is False
