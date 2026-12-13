import contextlib
from collections.abc import Generator
from os import PathLike
from typing import IO, Any, Self

from . import extra_functionality


class Path(extra_functionality.Path):
    """
    Overwrite existing methods with exception handling.
    """

    def touch(  # type: ignore[override]
        self, mode: int = 0o666, *, exist_ok: bool = True, mtime: float | None = None
    ) -> None:
        try:
            super().touch(mode=mode, exist_ok=exist_ok)
        except FileNotFoundError:
            self.create_parent()
            super().touch(mode=mode, exist_ok=exist_ok)
        if mtime is not None:
            self.mtime = mtime  # set time after touch or it is immediately overwritten

    def rmdir(self) -> None:
        with contextlib.suppress(FileNotFoundError):
            super().rmdir()

    def iterdir(self, *, missing_ok: bool = True) -> Generator[Self, None, None]:
        if self.exists() or not missing_ok:
            yield from super().iterdir()

    def rename(self, target: str | PathLike[str], *, exist_ok: bool = False) -> Self:
        target_path = self.__class__(target)
        rename = super().replace if exist_ok else super().rename
        try:
            rename(target_path)
        except OSError:
            import shutil

            inside_target = self.resolve().is_relative_to(target_path.resolve())
            if exist_ok and self.exists() and not inside_target:
                target_path.remove()
            elif target_path.exists():
                raise
            target_path.create_parent()
            shutil.move(self, target_path)
        return target_path

    def replace(self, target: str | PathLike[str]) -> Self:
        return self.rename(target, exist_ok=True)

    def open(self, mode: str = "r", **kwargs: Any) -> IO[Any]:  # type: ignore[override]
        try:
            res = super().open(mode, **kwargs)
        except FileNotFoundError:
            if "w" in mode or "a" in mode:
                self.create_parent()
                res = super().open(mode, **kwargs)
            else:
                raise
        return res
