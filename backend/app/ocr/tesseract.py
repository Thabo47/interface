from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess

import cv2
import numpy as np
import pytesseract
from pytesseract import Output

from app.core.config import settings
from app.ocr.types import OcrConfig


class TesseractUnavailableError(RuntimeError):
    pass


class OcrRecognitionError(RuntimeError):
    pass


@dataclass(frozen=True)
class TesseractWord:
    text: str
    left: int
    top: int
    width: int
    height: int
    confidence: float
    block_num: int
    par_num: int
    line_num: int


@dataclass(frozen=True)
class TesseractOutput:
    text: str
    confidence: float | None
    words: tuple[TesseractWord, ...]
    raw_tsv: dict[str, list[object]]
    configuration: OcrConfig
    used_fallback: bool = False


def resolve_tesseract_command(configured: str | None = None) -> str:
    configured = configured or settings.tesseract_cmd
    if configured != "tesseract":
        path = Path(configured)
        if path.is_file():
            return str(path)
        raise TesseractUnavailableError(
            f"Tesseract executable not found at {configured}.",
        )

    on_path = shutil.which("tesseract")
    if on_path:
        return on_path

    common_paths = (
        Path("C:/Program Files/Tesseract-OCR/tesseract.exe"),
        Path("C:/Program Files (x86)/Tesseract-OCR/tesseract.exe"),
    )
    for path in common_paths:
        if path.is_file():
            return str(path)

    raise TesseractUnavailableError(
        "Tesseract executable was not found. Install it or set TESSERACT_CMD.",
    )


class TesseractRecognizer:
    def __init__(self, command: str | None = None) -> None:
        self.command = resolve_tesseract_command(command)
        pytesseract.pytesseract.tesseract_cmd = self.command

    def version(self) -> str:
        try:
            result = subprocess.run(
                [self.command, "--version"],
                check=True,
                capture_output=True,
                text=True,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            raise TesseractUnavailableError(
                "Tesseract version could not be read.",
            ) from error
        return result.stdout.splitlines()[0]

    def recognize(
        self,
        image: np.ndarray,
        config: OcrConfig,
    ) -> TesseractOutput:
        try:
            raw = pytesseract.image_to_data(
                image,
                lang=config.language,
                config=config.to_config_string(),
                output_type=Output.DICT,
            )
        except (pytesseract.TesseractError, OSError) as error:
            raise OcrRecognitionError(
                "Tesseract recognition failed.",
            ) from error

        words: list[TesseractWord] = []
        count = len(raw.get("text", []))
        for index in range(count):
            text = str(raw["text"][index]).strip()
            if not text:
                continue
            try:
                confidence = float(raw["conf"][index])
            except (TypeError, ValueError):
                confidence = -1.0
            if confidence < 0:
                continue
            words.append(
                TesseractWord(
                    text=text,
                    left=int(raw["left"][index]),
                    top=int(raw["top"][index]),
                    width=int(raw["width"][index]),
                    height=int(raw["height"][index]),
                    confidence=confidence,
                    block_num=int(raw["block_num"][index]),
                    par_num=int(raw["par_num"][index]),
                    line_num=int(raw["line_num"][index]),
                ),
            )

        text = " ".join(word.text for word in words).strip()
        valid_confidences = [
            word.confidence for word in words if word.confidence >= 0
        ]
        confidence = (
            sum(valid_confidences) / len(valid_confidences)
            if valid_confidences
            else None
        )
        return TesseractOutput(
            text=text,
            confidence=confidence,
            words=tuple(words),
            raw_tsv=raw,
            configuration=config,
        )

    def recognize_with_fallback(
        self,
        image: np.ndarray,
        primary: OcrConfig,
        fallback: OcrConfig | None,
        *,
        minimum_confidence: float = 45.0,
    ) -> TesseractOutput:
        primary_output = self.recognize(image, primary)
        if (
            fallback is None
            or primary_output.text
            and (
                primary_output.confidence is None
                or primary_output.confidence >= minimum_confidence
            )
        ):
            return primary_output

        fallback_output = self.recognize(image, fallback)
        if (
            fallback_output.text
            and (
                fallback_output.confidence is None
                or fallback_output.confidence >= primary_output.confidence
                if primary_output.confidence is not None
                else True
            )
        ):
            return TesseractOutput(
                text=fallback_output.text,
                confidence=fallback_output.confidence,
                words=fallback_output.words,
                raw_tsv=fallback_output.raw_tsv,
                configuration=fallback_output.configuration,
                used_fallback=True,
            )
        return primary_output

    def recognize_layout(self, image: np.ndarray) -> TesseractOutput:
        return self.recognize(image, OcrConfig(psm=11))

