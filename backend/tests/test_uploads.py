from app.uploads.storage import PrivateFileStorage
from app.uploads.validation import UploadValidationError, validate_upload


def test_upload_validation_and_private_storage(tmp_path) -> None:
    metadata = validate_upload(
        "document.jpg",
        "image/jpeg",
        b"\xff\xd8\xffdocument-data",
    )
    assert metadata.sha256
    assert metadata.size_bytes > 0

    storage = PrivateFileStorage(str(tmp_path))
    reference = storage.store(b"private document")
    assert storage.read(reference) == b"private document"
    storage.delete(reference)
    assert not (tmp_path / reference).exists()


def test_upload_validation_rejects_mismatched_content() -> None:
    try:
        validate_upload("document.png", "image/png", b"not-a-png")
    except UploadValidationError:
        return
    raise AssertionError("Mismatched upload content was accepted.")

