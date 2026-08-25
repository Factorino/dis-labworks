from abc import abstractmethod
from typing import NewType, Protocol


TraceId = NewType("TraceId", str)


class ITraceProvider(Protocol):
    @abstractmethod
    def get_trace_id(self) -> TraceId: ...
