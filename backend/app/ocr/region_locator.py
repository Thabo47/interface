from dataclasses import dataclass
import re

import numpy as np

from app.ocr.tesseract import (
    TesseractOutput,
    TesseractRecognizer,
    TesseractWord,
)
from app.ocr.types import DocumentProfile, FieldDefinition


@dataclass(frozen=True)
class FieldRegion:
    field_code: str
    region: tuple[int, int, int, int]
    label_text: str
    label_confidence: float
    region_mode: str


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _word_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _group_lines(words: tuple[TesseractWord, ...]) -> list[list[TesseractWord]]:
    grouped: dict[tuple[int, int, int], list[TesseractWord]] = {}
    for word in words:
        key = (word.block_num, word.par_num, word.line_num)
        grouped.setdefault(key, []).append(word)
    return [sorted(items, key=lambda item: item.left) for items in grouped.values()]


def _label_match(
    line: list[TesseractWord],
    aliases: tuple[str, ...],
) -> tuple[str, float, int] | None:
    line_text = _normalize(" ".join(word.text for word in line))
    line_tokens = _word_tokens(line_text)
    for alias in aliases:
        normalized_alias = _normalize(alias)
        alias_tokens = _word_tokens(normalized_alias)
        if not alias_tokens:
            continue
        for index in range(len(line_tokens) - len(alias_tokens) + 1):
            if line_tokens[index : index + len(alias_tokens)] != alias_tokens:
                continue
            matched_words = line[index : index + len(alias_tokens)]
            confidence = sum(word.confidence for word in matched_words) / len(
                matched_words,
            )
            label_right = max(word.left + word.width for word in matched_words)
            return line_text, confidence, label_right
    return None


def _region_from_line(
    line: list[TesseractWord],
    image_shape: tuple[int, ...],
    field: FieldDefinition,
    label_right: int,
) -> tuple[int, int, int, int]:
    image_height, image_width = image_shape[:2]
    left = max(0, min(word.left for word in line))
    top = max(0, min(word.top for word in line))
    right = min(image_width, max(word.left + word.width for word in line))
    bottom = min(image_height, max(word.top + word.height for word in line))
    line_height = max(1, bottom - top)
    margin = max(3, round(line_height * 0.25))

    if field.region_mode == "label":
        region_x = max(0, left - margin)
        region_y = max(0, top - margin)
        region_width = max(1, min(image_width - region_x, right - left + margin * 2))
        region_height = max(
            1,
            min(image_height - region_y, bottom - top + margin * 2),
        )
    elif field.region_mode == "below_label":
        region_x = max(0, left - margin)
        region_y = min(image_height - 1, bottom)
        region_width = max(1, image_width - region_x)
        region_height = max(1, min(image_height - region_y, line_height * 3))
    else:
        region_x = min(image_width - 1, label_right + margin)
        region_y = max(0, top - margin)
        region_width = max(1, image_width - region_x)
        region_height = max(1, min(image_height - region_y, line_height + margin * 2))

    return region_x, region_y, region_width, region_height


def locate_field_regions(
    image: np.ndarray,
    profile: DocumentProfile,
    recognizer: TesseractRecognizer,
    layout_output: TesseractOutput | None = None,
) -> tuple[list[FieldRegion], dict[str, object]]:
    if layout_output is None:
        layout_output = recognizer.recognize_layout(image)
    regions: list[FieldRegion] = []
    lines = _group_lines(layout_output.words)

    for field in profile.fields:
        for line in lines:
            match = _label_match(line, field.label_aliases)
            if match is None:
                continue
            label_text, confidence, label_right = match
            region = _region_from_line(
                line,
                image.shape,
                field,
                label_right,
            )
            regions.append(
                FieldRegion(
                    field_code=field.code,
                    region=region,
                    label_text=label_text,
                    label_confidence=confidence,
                    region_mode=field.region_mode,
                ),
            )
            break

    layout = {
        "text": layout_output.text,
        "confidence": layout_output.confidence,
        "configuration": layout_output.configuration.to_config_string(),
        "raw_tsv": layout_output.raw_tsv,
    }
    return regions, layout
