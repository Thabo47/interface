import os
from pathlib import Path
from uuid import UUID, uuid4

from app.core.config import settings


class PrivateFileStorage:
    def __init__(self, root: str | None = None) -> None:
        self.root = Path(root or settings.upload_storage_root).resolve()

    def store(self, content: bytes) -> str:
        self.root.mkdir(parents=True, exist_ok=True)
        storage_ref = f"{uuid4()}.bin"
        target = self.root / storage_ref
        target.write_bytes(content)
        os.chmod(target, 0o600)
        return storage_ref

    def read(self, storage_ref: str) -> bytes:
        return self._validated_path(storage_ref).read_bytes()

    def delete(self, storage_ref: str) -> None:
        target = self._validated_path(storage_ref)
        if target.exists():
            target.unlink()

    def _validated_path(self, storage_ref: str) -> Path:
        try:
            UUID(storage_ref.removesuffix(".bin"))
        except ValueError:
            raise ValueError("Invalid private storage reference.") from None

        if not storage_ref.endswith(".bin"):
            raise ValueError("Invalid private storage reference.")
        return self.root / storage_ref

