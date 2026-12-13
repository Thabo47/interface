from datetime import datetime
import re

from app.ocr.normalization import normalize_field


def validate_field(kind: str, raw_text: str) -> tuple[str | None, str]:
    normalized = normalize_field(kind, raw_text)
    if normalized is None or not normalized:
        return None, "No usable value was recognised."

    if kind == "date":
        try:
            datetime.strptime(normalized, "%Y-%m-%d")
        except ValueError:
            return None, "The recognised date is not in a supported format."
        return normalized, "Date format is valid."

    if kind == "identifier":
        if not re.fullmatch(r"[A-Z0-9/-]+", normalized):
            return None, "The identifier contains unsupported characters."
        return normalized, (
            "Identifier characters are valid; document-specific format "
            "rules have not been configured."
        )

    if kind == "numeric":
        if not re.fullmatch(r"\d+(?:[.,]\d+)?", normalized):
            return None, "The recognised numeric value is invalid."
        return normalized, "Numeric characters are valid."

    return normalized, "General text was recognised."
