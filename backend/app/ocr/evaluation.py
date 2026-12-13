from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.ocr.types import FieldStatus, OcrResult


def _levenshtein(left: str, right: str) -> int:
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for left_index, left_char in enumerate(left, start=1):
        current = [left_index]
        for right_index, right_char in enumerate(right, start=1):
            current.append(
                min(
                    current[-1] + 1,
                    previous[right_index] + 1,
                    previous[right_index - 1]
                    + (left_char != right_char),
                ),
            )
        previous = current
    return previous[-1]


def character_error_rate(expected: str, actual: str) -> float:
    if not expected:
        return 0.0 if not actual else 1.0
    return _levenshtein(expected, actual) / len(expected)


@dataclass
class EvaluationReport:
    exact_matches: int
    evaluated_fields: int
    exact_match_accuracy: float
    character_error_rate: float
    missing_field_detection: float
    unreadable_field_detection: float
    processing_time_seconds: float
    field_details: list[dict[str, Any]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "exact_matches": self.exact_matches,
            "evaluated_fields": self.evaluated_fields,
            "exact_match_accuracy": round(self.exact_match_accuracy, 4),
            "character_error_rate": round(self.character_error_rate, 4),
            "missing_field_detection": round(
                self.missing_field_detection,
                4,
            ),
            "unreadable_field_detection": round(
                self.unreadable_field_detection,
                4,
            ),
            "processing_time_seconds": round(
                self.processing_time_seconds,
                4,
            ),
            "field_details": self.field_details,
        }


def evaluate_result(
    result: OcrResult,
    ground_truth: dict[str, Any],
) -> EvaluationReport:
    expected_fields = ground_truth.get("fields", {})
    expected_statuses = ground_truth.get("statuses", {})
    actual_by_code = {item.field_name: item for item in result.fields}
    details: list[dict[str, Any]] = []
    exact_matches = 0
    evaluated = 0
    cer_total = 0.0
    missing_total = 0
    missing_detected = 0
    unreadable_total = 0
    unreadable_detected = 0

    for field_code, expected_value in expected_fields.items():
        actual = actual_by_code.get(field_code)
        actual_value = actual.normalized_value if actual else None
        actual_status = actual.status.value if actual else "missing"
        expected_status = expected_statuses.get(field_code)

        if expected_value is None:
            missing_total += 1
            if actual_status in {
                FieldStatus.MISSING.value,
                FieldStatus.ABSENT.value,
            }:
                missing_detected += 1
        else:
            evaluated += 1
            expected_text = str(expected_value)
            exact = actual_value == expected_text
            if exact:
                exact_matches += 1
            cer_total += character_error_rate(
                expected_text,
                actual_value or "",
            )

        if expected_status == FieldStatus.UNREADABLE.value:
            unreadable_total += 1
            if actual_status == FieldStatus.UNREADABLE.value:
                unreadable_detected += 1

        details.append(
            {
                "field_code": field_code,
                "expected_value": expected_value,
                "actual_value": actual_value,
                "expected_status": expected_status,
                "actual_status": actual_status,
                "exact_match": (
                    actual_value == str(expected_value)
                    if expected_value is not None
                    else None
                ),
                "confidence": actual.confidence if actual else None,
            },
        )

    return EvaluationReport(
        exact_matches=exact_matches,
        evaluated_fields=evaluated,
        exact_match_accuracy=exact_matches / evaluated if evaluated else 0.0,
        character_error_rate=cer_total / evaluated if evaluated else 0.0,
        missing_field_detection=(
            missing_detected / missing_total if missing_total else 0.0
        ),
        unreadable_field_detection=(
            unreadable_detected / unreadable_total
            if unreadable_total
            else 0.0
        ),
        processing_time_seconds=result.processing_time_seconds,
        field_details=details,
    )


def load_ground_truth(path: str | Path) -> dict[str, Any]:
    import json

    return json.loads(Path(path).read_text(encoding="utf-8"))
