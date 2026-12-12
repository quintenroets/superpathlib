import hashlib
import math
import time

from hypothesis import given, strategies

from superpathlib import Path
from tests.content import Given, slower_test_settings


# avoid small numbers
@given(mtime=strategies.floats(min_value=0.1, max_value=time.time()))
def test_mtime(path: Path, mtime: float) -> None:
    assert isinstance(Path.mtime, property)
    path.mtime = mtime
    assert math.isclose(path.mtime, mtime, abs_tol=1e-3)


@slower_test_settings
@Given.bytes
def test_size(path: Path, content: bytes) -> None:
    assert isinstance(Path.size, property)
    path.byte_content = content
    assert path.size == len(content)


def test_filetypes(path: Path) -> None:
    filetype_mappings = {"text": "txt", "video": "mp4", "image": "jpg"}
    for filetype, extension in filetype_mappings.items():
        assert path.with_suffix(f".{extension}").filetype == filetype


@Given.bytes
def test_content_hash(path: Path, content: bytes) -> None:
    path.byte_content = content
    assert path.content_hash == hashlib.sha256(content).hexdigest()


def test_is_empty(directory: Path) -> None:
    assert directory.is_empty
    child = directory / "child"
    child.touch()
    assert not directory.is_empty
    child.text = "content"
    assert not child.is_empty


def test_default(path: Path) -> None:
    path.unlink()
    assert path.mtime == 0
