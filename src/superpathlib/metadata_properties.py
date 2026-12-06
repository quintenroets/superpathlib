import os

from . import base
from .utils import catch_missing


class Path(base.Path):
    """
    Properties to read & write metadata.
    """

    @property
    @catch_missing(default=0.0)
    def mtime(self) -> float:
        return self.stat().st_mtime

    @mtime.setter
    def mtime(self, time: float) -> None:
        os.utime(self, (time, time))  # set create time as well

    @property
    @catch_missing(default=0)
    def size(self) -> int:
        return self.stat().st_size

    @property
    def is_root(self) -> bool:
        path = self
        while not path.exists():
            path = path.parent
        return path.owner() == "root"

    @property
    def has_children(self) -> bool:
        return next(self.iterdir(), None) is not None if self.is_dir() else False

    @property
    def number_of_children(self) -> int:
        return sum(1 for _ in self.iterdir()) if self.is_dir() else 0

    @property
    def filetype(self) -> str | None:
        import mimetypes

        filetype = mimetypes.guess_type(self)[0]
        if filetype:
            filetype = filetype.split("/")[0]
        return filetype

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
