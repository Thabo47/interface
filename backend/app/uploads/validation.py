from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from app.core.config import settings


ALLOWED_MIME_TYPES = {
    "image/jpeg": (b"\xff\xd8\xff",),
    "image/png": (b"\x89PNG\r\n\x1a\n",),
    "application/pdf": (b"%PDF-",),
}


class UploadValidationError(ValueError):
    pass


@dataclass(frozen=True)
class UploadMetadata:
    filename: str
    mime_type: str
    size_bytes: int
    sha256: str


def validate_upload(
    filename: str,
    declared_mime_type: str,
    content: bytes,
) -> UploadMetadata:
    if not filename or Path(filename).name != filename or len(filename) > 255:
        raise UploadValidationError("The uploaded filename is invalid.")

    if declared_mime_type not in ALLOWED_MIME_TYPES:
        raise UploadValidationError("The uploaded file type is not supported.")

    if not content or len(content) > settings.upload_max_bytes:
        raise UploadValidationError("The uploaded file is empty or exceeds the size limit.")

    if not content.startswith(ALLOWED_MIME_TYPES[declared_mime_type]):
        raise UploadValidationError("The uploaded file content does not match its type.")

    return UploadMetadata(
        filename=filename,
        mime_type=declared_mime_type,
        size_bytes=len(content),
        sha256=sha256(content).hexdigest(),
    )

