from datetime import datetime, timezone
import json
from pathlib import Path

import cv2
import numpy as np

from app.ocr.preprocessing import (
    DocumentImages,
    create_region_overlay,
)
from app.ocr.region_locator import FieldRegion
from app.ocr.types import DocumentProfile, OcrResult


def _write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=True, default=str),
        encoding="utf-8",
    )


def save_debug_artifacts(
    *,
    debug_root: str,
    original: np.ndarray,
    boundary_points: np.ndarray,
    corrected: np.ndarray,
    images: DocumentImages,
    regions: list[FieldRegion],
    profile: DocumentProfile,
    result: OcrResult,
    layout: dict[str, object],
    crop_images: dict[str, np.ndarray],
) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    directory = Path(debug_root).resolve() / f"{profile.code}-{timestamp}"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "field_crops").mkdir(exist_ok=True)

    cv2.imwrite(str(directory / "original.png"), original)
    cv2.imwrite(str(directory / "corrected.png"), corrected)
    cv2.imwrite(str(directory / "grayscale.png"), images.grayscale)
    cv2.imwrite(str(directory / "denoised.png"), images.denoised)
    cv2.imwrite(str(directory / "contrast.png"), images.contrast)
    cv2.imwrite(str(directory / "thresholded.png"), images.thresholded)
    cv2.imwrite(str(directory / "sharpened.png"), images.sharpened)

    boundary_overlay = original.copy()
    cv2.polylines(
        boundary_overlay,
        [boundary_points.astype(np.int32)],
        True,
        (0, 255, 0),
        3,
    )
    cv2.imwrite(str(directory / "detected_boundary.png"), boundary_overlay)

    region_list = [
        (region.field_code, region.region)
        for region in regions
    ]
    overlay = create_region_overlay(corrected, region_list)
    cv2.imwrite(str(directory / "field_regions.png"), overlay)

    for field_code, crop in crop_images.items():
        cv2.imwrite(
            str(directory / "field_crops" / f"{field_code}.png"),
            crop,
        )

    _write_json(directory / "ocr.json", result.to_dict())
    _write_json(directory / "layout.json", layout)
    _write_json(
        directory / "profile.json",
        {
            "code": profile.code,
            "category": profile.category,
            "calibrated": profile.calibrated,
            "layout_status": profile.layout_status,
            "fields": [
                {
                    "code": item.code,
                    "kind": item.kind,
                    "required": item.required,
                    "label_aliases": item.label_aliases,
                    "primary_config": item.primary_config.to_config_string(),
                    "fallback_config": (
                        item.fallback_config.to_config_string()
                        if item.fallback_config
                        else None
                    ),
                }
                for item in profile.fields
            ],
        },
    )
    _write_json(
        directory / "timing.json",
        {
            "processing_time_seconds": result.processing_time_seconds,
            "orientation_degrees": result.orientation_degrees,
            "generated_at": timestamp,
        },
    )
    return str(directory)
