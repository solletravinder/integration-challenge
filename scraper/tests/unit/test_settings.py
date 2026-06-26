import pytest
from src.config.settings import Settings
from pydantic import ValidationError


def test_settings_loads_from_env(monkeypatch):
    monkeypatch.setenv("USERNAME", "user")
    monkeypatch.setenv("PASSWORD", "pass")
    monkeypatch.setenv("MFA_CODE", "123456")
    monkeypatch.setenv("HEADLESS", "true")
    s = Settings()
    assert s.USERNAME == "user"
    assert s.HEADLESS is True


def test_settings_missing_required(monkeypatch):
    monkeypatch.setenv("USERNAME", "")
    monkeypatch.setenv("PASSWORD", "")
    monkeypatch.setenv("MFA_CODE", "")
    with pytest.raises(ValidationError):
        Settings()


def test_headless_parsing(monkeypatch):
    monkeypatch.setenv("USERNAME", "u")
    monkeypatch.setenv("PASSWORD", "p")
    monkeypatch.setenv("MFA_CODE", "m")
    for val, expected in [
        ("true", True),
        ("false", False),
        ("0", False),
        ("1", True),
        ("no", False),
        ("yes", True),
    ]:
        monkeypatch.setenv("HEADLESS", val)
        assert Settings().HEADLESS is expected, f"HEADLESS={val}"


@pytest.mark.parametrize(
    "url,expected",
    [
        (
            "https://marketplace.dev-challenge.com",
            "https://marketplace.dev-challenge.com",
        ),
        (
            "http://localhost:8080/",
            "http://localhost:8080",
        ),
    ],
)
def test_base_url_valid(url, expected):
    s = Settings(USERNAME="u", PASSWORD="p", MFA_CODE="m", BASE_URL=url)
    assert s.BASE_URL == expected


@pytest.mark.parametrize(
    "url",
    [
        "ftp://example.com",
        "not-a-url",
        "https://",
    ],
)
def test_base_url_invalid(url):
    with pytest.raises(ValidationError):
        Settings(USERNAME="u", PASSWORD="p", MFA_CODE="m", BASE_URL=url)
