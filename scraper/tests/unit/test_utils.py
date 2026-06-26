import pytest
from src.utils.masking import mask_sensitive


@pytest.mark.parametrize(
    "value,expected",
    [
        ("4111111111111111", "••••••••••••1111"),
        ("1234567890", "••••••7890"),
        ("abc", "•••"),
    ],
)
def test_mask_sensitive(value, expected):
    assert mask_sensitive(value) == expected
