from datetime import datetime
import re


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def normalize_identifier(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9/-]", "", text).upper()


def normalize_numeric(text: str) -> str:
    return re.sub(r"[^\d.,]", "", text).strip()


def normalize_date(text: str) -> str | None:
    value = normalize_text(text)
    for date_format in (
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%Y-%m-%d",
        "%d/%m/%y",
        "%d-%m-%y",
    ):
        try:
            parsed = datetime.strptime(value, date_format)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def normalize_field(kind: str, raw_text: str) -> str | None:
    if kind == "date":
        return normalize_date(raw_text)
    if kind == "identifier":
        return normalize_identifier(raw_text)
    if kind == "numeric":
        return normalize_numeric(raw_text)
    return normalize_text(raw_text)

