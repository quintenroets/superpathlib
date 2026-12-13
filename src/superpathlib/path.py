import contextlib
import io
import os
import pathlib
import sys
from collections.abc import Callable, Generator, Iterable
from functools import cache, partial
from types import TracebackType
from typing import IO, TYPE_CHECKING, Any, Self, TypeVar, cast

if TYPE_CHECKING:
    from pydantic import GetCoreSchemaHandler
    from pydantic_core import CoreSchema

Owner = TypeVar("Owner", bound="Path")
T = TypeVar("T")
Getter = Callable[[Any], T]


class classproperty:  # noqa: N801
    def __init__(self, getter: Getter["Path"]) -> None:
        self.getter = getter

    def __get__(self, instance: object, owner: type[Owner]) -> Owner:
        return cast("Owner", self.getter(owner))


def catch_missing(default: object) -> Callable[[Getter[T]], Getter[T]]:
    def wrap_getter(function: Getter[T]) -> Getter[T]:
        def wrapper(self: Any) -> T:
            try:
                return function(self)
            except FileNotFoundError:
                return cast("T", default)

        return wrapper

    return wrap_getter


class Path(pathlib.Path):
    """Pathlib path with extended functionality."""

    # pathlib before 3.12 needs _flavour to subclass
    if sys.version_info < (3, 12):  # pragma: nocover
        _flavour = pathlib.Path()._flavour  # type: ignore[attr-defined] # noqa: SLF001

    HOME = classproperty(lambda cls: cls.home())
    docs = classproperty(lambda cls: cls.HOME / "Documents")
    scripts = classproperty(lambda cls: cls.docs / "Scripts")
    script_assets = classproperty(lambda cls: cls.scripts / "assets")
    assets = classproperty(lambda cls: cls.script_assets / cls.__module__.split(".")[0])
    draft = classproperty(lambda cls: cls.docs / "draft.txt")

    @property
    def byte_content(self) -> bytes:
        return self.read_bytes()

    @byte_content.setter
    def byte_content(self, value: bytes) -> None:
        self.write_bytes(value)

    @property
    @catch_missing(default="")
    def text(self) -> str:
        return io.TextIOWrapper(io.BytesIO(self.byte_content), encoding="utf-8").read()

    @text.setter
    def text(self, value: object) -> None:
        self.byte_content = str(value).replace("\n", os.linesep).encode()

    @property
    def lines(self) -> list[str]:
        return self.text.splitlines()

    @lines.setter
    def lines(self, value: Iterable[object]) -> None:
        self.text = "\n".join(str(line) for line in value)

    @property
    @catch_missing(default=None)
    def json(self) -> Any:
        import json

        return json.loads(self.byte_content)

    @json.setter
    def json(self, value: object) -> None:
        import json

        self.text = json.dumps(value)

    @property
    @catch_missing(default=None)
    def yaml(self) -> Any:
        import yaml

        loader = yaml.CSafeLoader if yaml.__with_libyaml__ else yaml.SafeLoader
        return yaml.load(self.byte_content, Loader=loader)  # noqa: S506

    @yaml.setter
    def yaml(self, value: object) -> None:
        import yaml

        dumper = yaml.CSafeDumper if yaml.__with_libyaml__ else yaml.SafeDumper
        self.text = yaml.dump(value, Dumper=dumper, width=1024)

    @property
    def cached_yaml(self) -> Any:
        cache_file = self.with_name(self.name + ".cache")
        if (mtime := self.mtime) and cache_file.mtime != mtime:
            cache_file.json = self.yaml
            cache_file.mtime = mtime
        return cache_file.json if mtime else None

    @property
    def encrypted(self) -> "EncryptedPath":
        suffix = ".gpg"
        path = self if self.suffix == suffix else self.with_suffix(self.suffix + suffix)
        return EncryptedPath(path)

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
            with super().open("rb") as file:
                hash_ = hashlib.file_digest(file, algorithm)
        else:
            hash_ = hashlib.new(algorithm)
            for path in sorted(self.rglob("*")):
                file_hash = path.content_hash if path.is_file() else ""
                hash_.update(f"{path.relative_to(self)}\0{file_hash}\0".encode())
        return hash_.hexdigest()

    def create_parent(self) -> Self:
        self.parent.mkdir(parents=True, exist_ok=True)
        return self.parent

    def copy_to(
        self, dest: Self, *, include_mtime: bool = True, only_if_newer: bool = False
    ) -> None:
        if not only_if_newer or self.mtime > dest.mtime:
            dest.byte_content = self.byte_content
            if include_mtime:
                dest.mtime = self.mtime

    def remove(self) -> None:
        remove = self.rmtree if self.is_dir() else self.unlink
        remove(missing_ok=True)

    def rmtree(
        self,
        *,
        missing_ok: bool = False,
        remove_root: bool = True,
        ignore_errors: bool = False,
    ) -> None:
        import shutil

        exceptions = (FileNotFoundError,) if missing_ok else ()
        handler_name = "onexc" if sys.version_info >= (3, 12) else "onerror"
        handler_argument: dict[str, Any] = {handler_name: handle_removal_error}
        with contextlib.suppress(*exceptions):
            shutil.rmtree(self, ignore_errors, **handler_argument)
        if not remove_root:
            self.mkdir()

    def subpath(self, *parts: str) -> Self:
        names = (part.replace(os.sep, "_").replace(".", "_") for part in parts)
        return self.joinpath(*names)

    @classmethod
    def tempdir(cls, *, in_memory: bool = True) -> Self:
        path = cls.tempfile(in_memory=in_memory, create=False)
        path.mkdir()
        return path

    @classmethod
    def tempfile(
        cls, *, in_memory: bool = True, create: bool = True, **kwargs: Any
    ) -> Self:
        """Create temporary file removed on exiting `with` block."""
        import tempfile

        if in_memory and (directory := cls("/dev", "shm")).exists():
            kwargs["dir"] = directory  # pragma: nocover
        with tempfile.NamedTemporaryFile(delete=not create, **kwargs) as file:
            return cls(file.name)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        self.remove()

    @classmethod
    def __get_pydantic_core_schema__(
        cls, source: type[Self], handler: "GetCoreSchemaHandler"
    ) -> "CoreSchema":
        from pydantic_core import core_schema

        return core_schema.no_info_after_validator_function(cls, handler(pathlib.Path))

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

    def replace(self, target: str | os.PathLike[str]) -> Self:
        return self.rename(target, exist_ok=True)

    def rename(self, target: str | os.PathLike[str], *, exist_ok: bool = False) -> Self:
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

    def open(self, mode: str = "r", **kwargs: Any) -> IO[Any]:  # type: ignore[override]
        open_ = partial(super().open, mode, **kwargs)
        writes = any(flag in mode for flag in "wax")
        return retry_with_parent(self, open_) if writes else open_()


class EncryptedPath(Path):
    @property
    def byte_content(self) -> bytes:
        return run_gpg(self.read_bytes(), "--decrypt")

    @byte_content.setter
    def byte_content(self, value: bytes) -> None:
        self.write_bytes(run_gpg(value, "--symmetric"))


def handle_removal_error(
    function: Callable[[str], Any],
    path: str,
    error: BaseException | tuple[type[BaseException], BaseException, TracebackType],
) -> None:
    exception = error[1] if isinstance(error, tuple) else error
    if isinstance(exception, PermissionError) and os.name == "nt":  # pragma: nocover
        Path(path).chmod(0o777)
        function(path)
    else:
        raise exception


def retry_with_parent(path: Path, function: Callable[[], T]) -> T:
    try:
        return function()
    except FileNotFoundError:
        path.create_parent()
        return function()


def run_gpg(data: bytes, command: str) -> bytes:
    import subprocess

    arguments = ("gpg", "--passphrase-fd", "0", "--batch", "--quiet", command)
    return subprocess.check_output(arguments, input=load_passphrase() + data)  # noqa: S603


@cache
def load_passphrase() -> bytes:
    from package_utils.secrets_ import load_secret

    return f"{load_secret('file encryption')}\n".encode()
