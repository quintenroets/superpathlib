import pathlib
import sys


class Path(pathlib.Path):
    # pathlib before 3.12 needs _flavour to subclass
    if sys.version_info < (3, 12):  # pragma: nocover
        _flavour = pathlib.Path()._flavour  # type: ignore[attr-defined] # noqa: SLF001
