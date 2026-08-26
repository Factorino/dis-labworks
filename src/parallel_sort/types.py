from typing import Any


# A value paired with the position it held in the input. Only these pairs ever cross a
# process boundary — never the original items, and never the key function itself.
type DecoratedItem = tuple[Any, int]
