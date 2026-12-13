from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

import numpy as np

from app.ocr.debug import save_debug_artifacts
from app.ocr.document_detection import (
    DocumentBoundary,
    DocumentDetectionError,
    align_document,
    correct_perspective,
    detect_document,
)
from app.ocr.orientation import select_document_orientation
from app.ocr.preprocessing import (
    DocumentImages,
    crop_region,
    load_document_pages,
)
from app.ocr.profiles import get_profile
from app.ocr.region_locator import FieldRegion, locate_field_regions
from app.ocr.tesseract import TesseractRecognizer
from app.ocr.types import (
    DocumentProfile,
    FieldResult,
    FieldStatus,
    OcrResult,
)
from app.ocr.validation import validate_field


class OcrProcessingError(RuntimeError):
    pass


@dataclass
class PageProcessingResult:
    original: np.ndarray
    boundary: DocumentBoundary
    corrected: np.ndarray
    images: DocumentImages
    regions: list[FieldRegion]
    layout: dict[str, object]
    crop_images: dict[str, np.ndarray]
    fields: list[FieldResult]
    processing_time_seconds: float
    orientation_degrees: int


class OcrService:
    def __init__(
        self,
        recognizer: TesseractRecognizer | None = None,
        *,
        debug_root: str | None = None,
    ) -> None:
        self.recognizer = recognizer or TesseractRecognizer()
        self.debug_root = debug_root

    def process(
        self,
        source: str | Path | bytes,
        document_type_code: str,
        *,
        debug_dir: str | None = None,
    ) -> OcrResult:
        started = perf_counter()
        profile = get_profile(document_type_code)
        pages = load_document_pages(source)

        page_results: list[PageProcessingResult] = []
        for page in pages:
            try:
                page_results.append(self._process_page(page, profile))
            except DocumentDetectionError:
                continue

        if not page_results:
            raise OcrProcessingError(
                "A reliable document boundary could not be detected "
                "in any input page.",
            )

        selected = max(
            page_results,
            key=lambda result: (
                sum(
                    field.status == FieldStatus.EXTRACTED
                    for field in result.fields
                ),
                sum(
                    field.confidence or 0.0
                    for field in result.fields
                ),
            ),
        )
        result = OcrResult(
            document_type_code=document_type_code,
            profile_layout_status=profile.layout_status,
            profile_calibrated=profile.calibrated,
            fields=selected.fields,
            processing_time_seconds=perf_counter() - started,
            orientation_degrees=selected.orientation_degrees,
            detected_boundary=selected.boundary.points.astype(int).tolist(),
        )

        if debug_dir:
            result.debug_directory = save_debug_artifacts(
                debug_root=debug_dir,
                original=selected.original,
                boundary_points=selected.boundary.points,
                corrected=selected.corrected,
                images=selected.images,
                regions=selected.regions,
                profile=profile,
                result=result,
                layout=selected.layout,
                crop_images=selected.crop_images,
            )
        return result

    def _process_page(
        self,
        page: np.ndarray,
        profile: DocumentProfile,
    ) -> PageProcessingResult:
        started = perf_counter()
        boundary = detect_document(page)
        corrected = correct_perspective(page, boundary)
        corrected = align_document(corrected)
        orientation = select_document_orientation(corrected, self.recognizer)
        corrected = orientation.image
        images = orientation.images

        regions, layout = locate_field_regions(
            images.contrast,
            profile,
            self.recognizer,
            orientation.layout_output,
        )
        regions_by_code = {region.field_code: region for region in regions}
        crop_images: dict[str, np.ndarray] = {}
        fields: list[FieldResult] = []

        for field_definition in profile.fields:
            field = self._extract_field(
                field_definition,
                regions_by_code.get(field_definition.code),
                images,
                crop_images,
            )
            fields.append(field)

        return PageProcessingResult(
            original=page,
            boundary=boundary,
            corrected=corrected,
            images=images,
            regions=regions,
            layout=layout,
            crop_images=crop_images,
            fields=fields,
            processing_time_seconds=perf_counter() - started,
            orientation_degrees=orientation.degrees,
        )

    def _extract_field(
        self,
        field_definition,
        region: FieldRegion | None,
        images: DocumentImages,
        crop_images: dict[str, np.ndarray],
    ) -> FieldResult:
        if field_definition.presence == "absent":
            return FieldResult(
                field_name=field_definition.code,
                raw_text=None,
                normalized_value=None,
                confidence=None,
                status=FieldStatus.ABSENT,
                validation_message="The field is absent in this document profile.",
                ocr_configuration=field_definition.primary_config.to_config_string(),
            )
        if field_definition.presence == "not_applicable":
            return FieldResult(
                field_name=field_definition.code,
                raw_text=None,
                normalized_value=None,
                confidence=None,
                status=FieldStatus.NOT_APPLICABLE,
                validation_message="The field is not applicable to this document.",
                ocr_configuration=field_definition.primary_config.to_config_string(),
            )

        if region is None:
            return FieldResult(
                field_name=field_definition.code,
                raw_text=None,
                normalized_value=None,
                confidence=None,
                status=FieldStatus.MISSING,
                validation_message=(
                    "Field label was not located; field presence is unknown."
                ),
                ocr_configuration=field_definition.primary_config.to_config_string(),
            )

        crop = crop_region(images.thresholded, region.region)
        crop_images[field_definition.code] = crop
        output = self.recognizer.recognize_with_fallback(
            crop,
            field_definition.primary_config,
            field_definition.fallback_config,
        )
        config_used = output.configuration.to_config_string()
        if output.used_fallback:
            config_used += " (fallback used)"

        if not output.text:
            return FieldResult(
                field_name=field_definition.code,
                raw_text=None,
                normalized_value=None,
                confidence=output.confidence,
                status=FieldStatus.UNREADABLE,
                validation_message="A field region was located but no text was read.",
                ocr_configuration=config_used,
                raw_tsv=output.raw_tsv,
            )

        normalized, message = validate_field(
            field_definition.kind,
            output.text,
        )
        status = (
            FieldStatus.EXTRACTED
            if output.confidence is None or output.confidence >= 60.0
            else FieldStatus.UNREADABLE
        )
        if status == FieldStatus.UNREADABLE:
            message = (
                "The field text was read but confidence was below the "
                "processing threshold."
            )
        return FieldResult(
            field_name=field_definition.code,
            raw_text=output.text,
            normalized_value=normalized,
            confidence=output.confidence,
            status=status,
            validation_message=message,
            ocr_configuration=config_used,
            raw_tsv=output.raw_tsv,
        )
