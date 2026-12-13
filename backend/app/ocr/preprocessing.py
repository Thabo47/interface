from dataclasses import dataclass
from pathlib import Path

import cv2
import pymupdf as fitz
import numpy as np


class ImageLoadError(ValueError):
    pass


@dataclass
class DocumentImages:
    original: np.ndarray
    corrected: np.ndarray
    grayscale: np.ndarray
    denoised: np.ndarray
    contrast: np.ndarray
    thresholded: np.ndarray
    sharpened: np.ndarray


def load_image(source: str | Path | bytes) -> np.ndarray:
    if isinstance(source, (str, Path)):
        path = Path(source)
        if not path.is_file():
            raise ImageLoadError(f"Image file not found: {path}")
        data = path.read_bytes()
    else:
        data = source

    if not data:
        raise ImageLoadError("The image source is empty.")
    array = np.frombuffer(data, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ImageLoadError("The image could not be decoded.")
    return image


def load_pdf_pages(source: str | Path | bytes) -> list[np.ndarray]:
    if isinstance(source, (str, Path)):
        document = fitz.open(str(source))
    else:
        document = fitz.open(stream=source, filetype="pdf")

    pages: list[np.ndarray] = []
    try:
        for page_number in range(document.page_count):
            page = document.load_page(page_number)
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
            array = np.frombuffer(pixmap.samples, dtype=np.uint8)
            image = array.reshape(pixmap.height, pixmap.width, 3)
            pages.append(cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
    finally:
        document.close()

    if not pages:
        raise ImageLoadError("The PDF contains no pages.")
    return pages


def load_document_pages(source: str | Path | bytes) -> list[np.ndarray]:
    if isinstance(source, (str, Path)):
        path = Path(source)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            return load_pdf_pages(path)
        return [load_image(path)]
    if source.startswith(b"%PDF-"):
        return load_pdf_pages(source)
    return [load_image(source)]


def resize_image(
    image: np.ndarray,
    *,
    max_dimension: int = 2400,
    min_dimension: int = 900,
) -> np.ndarray:
    height, width = image.shape[:2]
    scale = 1.0
    if max(height, width) > max_dimension:
        scale = max_dimension / max(height, width)
    elif min(height, width) < min_dimension:
        scale = min_dimension / min(height, width)
    if scale == 1.0:
        return image.copy()
    new_width = max(1, round(width * scale))
    new_height = max(1, round(height * scale))
    interpolation = cv2.INTER_CUBIC if scale > 1.0 else cv2.INTER_AREA
    return cv2.resize(
        image,
        (new_width, new_height),
        interpolation=interpolation,
    )


def to_grayscale(image: np.ndarray) -> np.ndarray:
    if len(image.shape) == 2:
        return image.copy()
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def remove_noise(grayscale: np.ndarray) -> np.ndarray:
    return cv2.bilateralFilter(grayscale, 9, 75, 75)


def enhance_contrast(grayscale: np.ndarray) -> np.ndarray:
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(grayscale)


def adaptive_threshold(contrast: np.ndarray) -> np.ndarray:
    return cv2.adaptiveThreshold(
        contrast,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )


def sharpen_image(image: np.ndarray) -> np.ndarray:
    kernel = np.array(
        [[0, -1, 0], [-1, 5, -1], [0, -1, 0]],
        dtype=np.float32,
    )
    sharpened = cv2.filter2D(image, -1, kernel)
    return cv2.convertScaleAbs(sharpened)


def preprocess_document(corrected: np.ndarray) -> DocumentImages:
    resized = resize_image(corrected)
    grayscale = to_grayscale(resized)
    denoised = remove_noise(grayscale)
    contrast = enhance_contrast(denoised)
    thresholded = adaptive_threshold(contrast)
    sharpened = sharpen_image(contrast)
    return DocumentImages(
        original=resized,
        corrected=resized,
        grayscale=grayscale,
        denoised=denoised,
        contrast=contrast,
        thresholded=thresholded,
        sharpened=sharpened,
    )


def crop_region(
    image: np.ndarray,
    region: tuple[int, int, int, int],
) -> np.ndarray:
    x, y, width, height = region
    image_height, image_width = image.shape[:2]
    x = max(0, min(image_width - 1, x))
    y = max(0, min(image_height - 1, y))
    width = max(1, min(image_width - x, width))
    height = max(1, min(image_height - y, height))
    return image[y : y + height, x : x + width].copy()


def create_region_overlay(
    image: np.ndarray,
    regions: list[tuple[str, tuple[int, int, int, int]]],
) -> np.ndarray:
    overlay = image.copy()
    if len(overlay.shape) == 2:
        overlay = cv2.cvtColor(overlay, cv2.COLOR_GRAY2BGR)
    for index, (name, (x, y, width, height)) in enumerate(regions):
        color = (
            int((index * 67) % 255),
            int((index * 113) % 255),
            int((index * 181) % 255),
        )
        cv2.rectangle(
            overlay,
            (x, y),
            (x + width, y + height),
            color,
            2,
        )
        cv2.putText(
            overlay,
            name,
            (x, max(15, y - 5)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            color,
            1,
            cv2.LINE_AA,
        )
    return overlay

