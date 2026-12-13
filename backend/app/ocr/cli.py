import argparse
import json
from pathlib import Path

from app.ocr.evaluation import evaluate_result, load_ground_truth
from app.ocr.service import OcrService
from app.ocr.tesseract import TesseractRecognizer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run Veri-Fi OCR against a local image or PDF.",
    )
    parser.add_argument("--input", required=True, help="Input image or PDF")
    parser.add_argument(
        "--document-type",
        required=True,
        choices=[
            "driver_license",
            "vehicle_license_disc",
            "public_transport_permit_a",
            "public_transport_permit_b",
            "public_transport_permit_c",
            "public_transport_permit_d",
        ],
    )
    parser.add_argument(
        "--ground-truth",
        help="Optional JSON ground-truth file",
    )
    parser.add_argument(
        "--debug-dir",
        help="Private directory for OCR debug artifacts",
    )
    parser.add_argument(
        "--tesseract-cmd",
        help="Tesseract executable path",
    )
    return parser


def main() -> None:
    arguments = build_parser().parse_args()
    recognizer = TesseractRecognizer(arguments.tesseract_cmd)
    service = OcrService(recognizer)
    result = service.process(
        Path(arguments.input),
        arguments.document_type,
        debug_dir=arguments.debug_dir,
    )
    output: dict[str, object] = {
        "tesseract_version": recognizer.version(),
        "ocr": result.to_dict(),
    }

    if arguments.ground_truth:
        ground_truth = load_ground_truth(arguments.ground_truth)
        output["evaluation"] = evaluate_result(
            result,
            ground_truth,
        ).to_dict()

    print(json.dumps(output, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
