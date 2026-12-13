from superpathlib import Path, classproperty
from tests.content import Given


@Given.bytes
def test_common_directory_functionality(path: Path, content: bytes) -> None:
    common_directory_path = Path.HOME / path
    common_directory_path.byte_content = content
    assert common_directory_path.byte_content == content


@Given.bytes
def test_instance_common_directory_functionality(path: Path, content: bytes) -> None:
    common_directory_path = Path().HOME / path
    common_directory_path.byte_content = content
    assert common_directory_path.byte_content == content


def test_common_directories() -> None:
    paths = (
        Path.HOME,
        Path.docs,
        Path.scripts,
        Path.assets,
        Path.script_assets,
        Path.draft,
    )
    for path in paths:
        assert path


def test_override() -> None:
    class SubPath(Path):
        HOME = classproperty(lambda cls: cls("HOME"))

    assert SubPath.docs.is_relative_to(SubPath.HOME)
