from collections.abc import Callable
from typing import Any, TypeVar, cast

T = TypeVar("T")
Getter = Callable[[Any], T]


def catch_missing(default: object) -> Callable[[Getter[T]], Getter[T]]:
    def wrap_getter(function: Getter[T]) -> Getter[T]:
        def wrapper(self: Any) -> T:
            try:
                return function(self)
            except FileNotFoundError:
                return cast("T", default)

        return wrapper

    return wrap_getter
