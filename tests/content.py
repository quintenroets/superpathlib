from hypothesis import given, settings, strategies
from hypothesis.strategies import SearchStrategy

Content = dict[str, "Content"] | list["Content"] | str | int | float | bool | None

alphabet = strategies.characters(exclude_categories=("Cc", "Cs", "Zl", "Zp"))

scalars = (
    strategies.none()
    | strategies.booleans()
    | strategies.integers()
    | strategies.floats(allow_nan=False)
    | strategies.text()
)


def nesting_strategy(children: SearchStrategy[Content]) -> SearchStrategy[Content]:
    dictionaries = strategies.dictionaries(strategies.text(), children)
    return strategies.lists(children) | dictionaries


class Strategies:
    text = strategies.text(alphabet=alphabet)
    lines = strategies.lists(text.filter(bool))
    serializable = strategies.recursive(scalars, nesting_strategy)


class Given:
    bytes = given(content=strategies.binary())
    lines = given(content=Strategies.lines)


slower_test_settings = settings(max_examples=10, deadline=1000)
