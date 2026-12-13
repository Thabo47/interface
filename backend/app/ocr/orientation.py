from dataclasses import dataclass

import cv2
import numpy as np

from app.ocr.preprocessing import DocumentImages, preprocess_document
from app.ocr.tesseract import TesseractOutput, TesseractRecognizer


@dataclass(frozen=True)
class OrientationResult:
    image: np.ndarray
    images: DocumentImages
    layout_output: TesseractOutput
    degrees: int


def select_document_orientation(
    corrected: np.ndarray,
    recognizer: TesseractRecognizer,
) -> OrientationResult:
    candidates = (
        (0, corrected),
        (90, cv2.rotate(corrected, cv2.ROTATE_90_CLOCKWISE)),
        (180, cv2.rotate(corrected, cv2.ROTATE_180)),
        (270, cv2.rotate(corrected, cv2.ROTATE_90_COUNTERCLOCKWISE)),
    )

    best: OrientationResult | None = None
    best_score = -1.0
    for degrees, candidate in candidates:
        images = preprocess_document(candidate)
        layout_output = recognizer.recognize_layout(images.contrast)
        score = layout_output.confidence or 0.0
        if score > best_score:
            best_score = score
            best = OrientationResult(
                image=candidate,
                images=images,
                layout_output=layout_output,
                degrees=degrees,
            )

    if best is None:
        raise RuntimeError("No document orientation candidate was available.")
    return best
