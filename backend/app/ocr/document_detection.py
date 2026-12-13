from dataclasses import dataclass

import cv2
import numpy as np


class DocumentDetectionError(ValueError):
    pass


@dataclass(frozen=True)
class DocumentBoundary:
    points: np.ndarray
    area_ratio: float


def _order_points(points: np.ndarray) -> np.ndarray:
    ordered = np.zeros((4, 2), dtype=np.float32)
    sums = points.sum(axis=1)
    differences = np.diff(points, axis=1).reshape(-1)
    ordered[0] = points[np.argmin(sums)]
    ordered[2] = points[np.argmax(sums)]
    ordered[1] = points[np.argmin(differences)]
    ordered[3] = points[np.argmax(differences)]
    return ordered


def _candidate_points(contour: np.ndarray) -> np.ndarray | None:
    perimeter = cv2.arcLength(contour, True)
    for epsilon in (0.01, 0.02, 0.03, 0.04, 0.05, 0.08):
        approximation = cv2.approxPolyDP(
            contour,
            epsilon * perimeter,
            True,
        )
        if len(approximation) == 4 and cv2.isContourConvex(approximation):
            return approximation.reshape(4, 2).astype(np.float32)
    return None


def _threshold_candidates(processing: np.ndarray) -> list[np.ndarray]:
    gray = cv2.cvtColor(processing, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )
    kernel = np.ones((9, 9), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )
    return list(contours)


def detect_document(
    image: np.ndarray,
    *,
    min_area_ratio: float = 0.10,
    max_area_ratio: float = 0.97,
) -> DocumentBoundary:
    height, width = image.shape[:2]
    image_area = float(height * width)
    scale = min(1.0, 1600 / max(height, width))
    if scale < 1.0:
        processing = cv2.resize(
            image,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_AREA,
        )
    else:
        processing = image.copy()

    gray = cv2.cvtColor(processing, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE,
    )
    contours = list(contours) + _threshold_candidates(processing)
    candidates: list[tuple[float, np.ndarray]] = []
    for contour in sorted(contours, key=cv2.contourArea, reverse=True):
        area = cv2.contourArea(contour)
        area_ratio = area / (processing.shape[0] * processing.shape[1])
        if not min_area_ratio <= area_ratio <= max_area_ratio:
            continue
        points = _candidate_points(contour)
        if points is None:
            continue
        candidates.append((area_ratio, points))

    if not candidates:
        raise DocumentDetectionError(
            "A reliable four-sided document boundary could not be detected.",
        )

    area_ratio, points = max(candidates, key=lambda item: item[0])
    points = _order_points(points)
    points /= scale
    return DocumentBoundary(
        points=points,
        area_ratio=area_ratio,
    )


def correct_perspective(
    image: np.ndarray,
    boundary: DocumentBoundary,
) -> np.ndarray:
    points = boundary.points
    width_top = np.linalg.norm(points[1] - points[0])
    width_bottom = np.linalg.norm(points[2] - points[3])
    height_left = np.linalg.norm(points[3] - points[0])
    height_right = np.linalg.norm(points[2] - points[1])
    width = max(int(max(width_top, width_bottom)), 1)
    height = max(int(max(height_left, height_right)), 1)

    destination = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
        dtype=np.float32,
    )
    matrix = cv2.getPerspectiveTransform(points, destination)
    corrected = cv2.warpPerspective(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    if corrected.shape[0] < 20 or corrected.shape[1] < 20:
        raise DocumentDetectionError("The detected document is too small to process.")
    return corrected


def align_document(image: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    binary = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )[1]
    coordinates = cv2.findNonZero(cv2.bitwise_not(binary))
    if coordinates is None:
        return image

    rectangle = cv2.minAreaRect(coordinates)
    angle = rectangle[-1]
    if angle < -45:
        angle += 90
    elif angle > 45:
        angle -= 90
    if abs(angle) < 0.5:
        return image

    height, width = image.shape[:2]
    center = (width / 2.0, height / 2.0)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
