from pathlib import Path

import pytest

from app.ocr.evaluation import character_error_rate
from app.ocr.normalization import normalize_field
from app.ocr.preprocessing import load_image, preprocess_document
from app.ocr.profiles import PROFILES, get_profile
from app.ocr.tesseract import OcrConfig, TesseractRecognizer
from app.ocr.validation import validate_field


HERO_IMAGE = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "assets"
    / "hero.png"
)


def test_supported_document_profiles() -> None:
    assert set(PROFILES) == {
        "driver_license",
        "vehicle_license_disc",
        "public_transport_permit_a",
        "public_transport_permit_b",
        "public_transport_permit_c",
        "public_transport_permit_d",
    }
    assert not get_profile("driver_license").calibrated
    assert get_profile("public_transport_permit_a").fields == (
        get_profile("public_transport_permit_b").fields
    )


def test_date_normalization_and_validation() -> None:
    normalized = normalize_field("date", "31/12/2026")
    assert normalized == "2026-12-31"
    assert validate_field("date", "31/12/2026")[0] == "2026-12-31"
    assert validate_field("date", "31/02/2026")[0] is None


def test_identifier_normalization() -> None:
    assert normalize_field("identifier", "ab 12-34") == "AB12-34"


def test_preprocessing_on_available_image() -> None:
    image = load_image(HERO_IMAGE)
    images = preprocess_document(image)
    assert images.grayscale.shape == images.corrected.shape[:2]
    assert images.thresholded.shape == images.grayscale.shape
    assert images.sharpened.shape == images.grayscale.shape


def test_tesseract_recognizes_available_image() -> None:
    recognizer = TesseractRecognizer()
    version = recognizer.version()
    assert "tesseract" in version.lower()

    output = recognizer.recognize(
        load_image(HERO_IMAGE),
        OcrConfig(psm=11),
    )
    assert "text" in output.raw_tsv
    assert "conf" in output.raw_tsv


def test_character_error_rate() -> None:
    assert character_error_rate("ABC", "ABX") == pytest.approx(1 / 3)
