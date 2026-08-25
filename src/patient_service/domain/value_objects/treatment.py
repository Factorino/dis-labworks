from typing import ClassVar

from patient_service.domain.value_objects.base import ValueObject, value_object
from patient_service.domain.value_objects.text import Text


@value_object
class Treatment(Text, ValueObject):
    _FIELD_NAME: ClassVar[str] = "Treatment"
    _MIN_LENGTH: ClassVar[int] = 3
    _MAX_LENGTH: ClassVar[int] = 1000
