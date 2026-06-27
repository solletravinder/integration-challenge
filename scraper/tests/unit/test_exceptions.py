import pytest
from src.exceptions.auth_exception import AuthException
from src.exceptions.validation_exception import ValidationException


class TestAuthException:
    def test_default_message(self):
        exc = AuthException()
        assert str(exc) == "Authentication failed"

    def test_custom_message(self):
        exc = AuthException("Token expired")
        assert str(exc) == "Token expired"


class TestValidationException:
    def test_default_message(self):
        exc = ValidationException()
        assert str(exc) == "Validation failed"

    def test_custom_message(self):
        exc = ValidationException("Field is required")
        assert str(exc) == "Field is required"
