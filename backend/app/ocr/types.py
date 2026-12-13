from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class FieldStatus(str, Enum):
    EXTRACTED = "extracted"
    MISSING = "missing"
    UNREADABLE = "unreadable"
    ABSENT = "absent"
    NOT_APPLICABLE = "not_applicable"


@dataclass(frozen=True)
class OcrConfig:
    psm: int
    whitelist: str | None = None
    language: str = "eng"
    preserve_spaces: bool = True

    def to_config_string(self) -> str:
        parts = [f"--oem 1 --psm {self.psm}"]
        if self.whitelist:
            parts.append(
                f"-c tessedit_char_whitelist={self.whitelist}",
            )
        if self.preserve_spaces:
            parts.append("-c preserve_interword_spaces=1")
        return " ".join(parts)


@dataclass(frozen=True)
class FieldDefinition:
    code: str
    label_aliases: tuple[str, ...]
    kind: str
    required: bool
    primary_config: OcrConfig
    fallback_config: OcrConfig | None = None
    region_mode: str = "right_of_label"
    presence: str = "unknown"


@dataclass(frozen=True)
class DocumentProfile:
    code: str
    category: str
    fields: tuple[FieldDefinition, ...]
    calibrated: bool = False
    layout_status: str = "unconfirmed"


@dataclass
class FieldResult:
    field_name: str
    raw_text: str | None
    normalized_value: str | None
    confidence: float | None
    status: FieldStatus
    validation_message: str
    ocr_configuration: str
    raw_tsv: dict[str, list[object]] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "field_name": self.field_name,
            "raw_text": self.raw_text,
            "normalized_value": self.normalized_value,
            "confidence": self.confidence,
            "status": self.status.value,
            "validation_message": self.validation_message,
            "ocr_configuration": self.ocr_configuration,
            "raw_tsv": self.raw_tsv,
        }


@dataclass
class OcrResult:
    document_type_code: str
    profile_layout_status: str
    profile_calibrated: bool
    fields: list[FieldResult] = field(default_factory=list)
    processing_time_seconds: float = 0.0
    orientation_degrees: int = 0
    detected_boundary: list[list[int]] | None = None
    debug_directory: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "document_type_code": self.document_type_code,
            "profile_layout_status": self.profile_layout_status,
            "profile_calibrated": self.profile_calibrated,
            "fields": [item.to_dict() for item in self.fields],
            "processing_time_seconds": round(self.processing_time_seconds, 4),
            "orientation_degrees": self.orientation_degrees,
            "detected_boundary": self.detected_boundary,
            "debug_directory": self.debug_directory,
        }

