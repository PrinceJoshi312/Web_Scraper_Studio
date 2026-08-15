import pytest
from app.fetch.base import validate_url, URLValidationError


def test_valid_urls():
    assert validate_url("https://example.com") == "https://example.com"
    assert validate_url("http://toprankers.com/cbse-syllabus") == "http://toprankers.com/cbse-syllabus"
    assert validate_url("toprankers.com") == "https://toprankers.com"


def test_invalid_urls():
    with pytest.raises(URLValidationError):
        validate_url("http://localhost:8000")

    with pytest.raises(URLValidationError):
        validate_url("http://127.0.0.1/secret")

    with pytest.raises(URLValidationError):
        validate_url("ftp://example.com/file.txt")
