import contextlib
from collections.abc import Callable, Generator
from functools import partial
from os import PathLike
from typing import IO, Any, Self, TypeVar

from . import extra_functionality

T = TypeVar("T")


class Path(extra_functionality.Path):
    def touch(self, *args: Any, mtime: float | None = None, **kwargs: Any) -> None:
        retry_with_parent(self, partial(super().touch, *args, **kwargs))
        if mtime is not None:
            self.mtime = mtime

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
        open_ = partial(super().open, mode, **kwargs)
        writes = any(flag in mode for flag in "wax")
        return retry_with_parent(self, open_) if writes else open_()


def retry_with_parent(path: Path, function: Callable[[], T]) -> T:
    try:
        return function()
    except FileNotFoundError:
        path.create_parent()
        return function()
