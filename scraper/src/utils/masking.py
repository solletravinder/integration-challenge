import re


def mask_sensitive(value: str) -> str:
    if not isinstance(value, str):
        value = str(value)
    if len(value) <= 4:
        return "•" * len(value)
    masked = re.sub(r".(?=.{4})", "•", value)
    return masked
