from dataclasses import dataclass
from typing import override


@dataclass(slots=True)
class MissingTraceIdError(Exception):
    header: str

    @override
    def __str__(self) -> str:
        return f"Required trace id header '{self.header}' is missing"
