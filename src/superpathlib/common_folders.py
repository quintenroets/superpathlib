from collections.abc import Callable
from typing import Any, TypeVar, cast

from . import base

Owner = TypeVar("Owner", bound=base.Path)


class classproperty:  # noqa: N801
    def __init__(self, getter: Callable[[Any], base.Path]) -> None:
        self.getter = getter

    def __get__(self, instance: object, owner: type[Owner]) -> Owner:
        return cast("Owner", self.getter(owner))


class Path(base.Path):
    HOME = classproperty(lambda cls: cls.home())
    docs = classproperty(lambda cls: cls.HOME / "Documents")
    scripts = classproperty(lambda cls: cls.docs / "Scripts")
    script_assets = classproperty(lambda cls: cls.scripts / "assets")
    assets = classproperty(lambda cls: cls.script_assets / cls.__module__.split(".")[0])
    draft = classproperty(lambda cls: cls.docs / "draft.txt")
