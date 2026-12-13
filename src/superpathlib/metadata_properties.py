import os

from . import base
from .utils import catch_missing


class Path(base.Path):
    @property
    @catch_missing(default=0.0)
    def mtime(self) -> float:
        return self.stat().st_mtime

    @mtime.setter
    def mtime(self, value: float) -> None:
        os.utime(self, (value, value))

    @property
    @catch_missing(default=0)
    def size(self) -> int:
        return self.stat().st_size

    @property
    def is_empty(self) -> bool:
        return not any(self.iterdir()) if self.is_dir() else self.size == 0

    @property
    def filetype(self) -> str | None:
        import mimetypes

        mime_type = mimetypes.guess_type(self)[0]
        return mime_type.split("/")[0] if mime_type else None

    @property
    def content_hash(self) -> str:
        import hashlib

        algorithm = "sha256"
        if self.is_file():
            with self.open("rb") as file:
                hash_ = hashlib.file_digest(file, algorithm)
        else:
            hash_ = hashlib.new(algorithm)
            for path in sorted(self.rglob("*")):
                file_hash = path.content_hash if path.is_file() else ""
                hash_.update(f"{path.relative_to(self)}\0{file_hash}\0".encode())
        return hash_.hexdigest()
