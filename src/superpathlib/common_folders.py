import abc
import sys
from typing import Any, Self, cast

from simple_classproperty import classproperty

from . import base


def enable_classproperties(cls: type) -> None:  # pragma: nocover
    for name, method in vars(cls).items():
        if isinstance(method, classmethod):
            wrapped_method = method.__func__
            if isinstance(wrapped_method, classproperty):
                setattr(cls, name, wrapped_method)


class PropertyMeta(abc.ABCMeta):
    def __new__(
        cls: type["PropertyMeta"],
        name: str,
        bases: tuple[type, ...],
        attributes: dict[str, Any],
    ) -> "PropertyMeta":
        meta_class = super().__new__(cls, name, bases, attributes)
        if sys.version_info >= (3, 13):
            enable_classproperties(meta_class)  # pragma: nocover
        return meta_class


class Path(base.Path, metaclass=PropertyMeta):
    @classmethod
    @classproperty
    def HOME(cls) -> Self:  # noqa: N802
        return cls.home()

    @classmethod
    @classproperty
    def docs(cls) -> Self:
        return cast("Self", cls.HOME / "Documents")

    @classmethod
    @classproperty
    def scripts(cls) -> Self:
        return cast("Self", cls.docs / "Scripts")

    @classmethod
    @classproperty
    def script_assets(cls) -> Self:
        return cast("Self", cls.scripts / "assets")

    @classmethod
    @classproperty
    def assets(cls) -> Self:
        """Overridden by child classes to point at their project's assets."""
        return cast("Self", cls.script_assets)

    @classmethod
    @classproperty
    def draft(cls) -> Self:
        return cast("Self", cls.docs / "draft.txt")
