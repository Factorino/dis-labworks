from typing import ClassVar, override

from patient_service.domain.errors.base import ValidationError
from patient_service.domain.value_objects.base import ValueObject, value_object


@value_object
class Text(ValueObject):
    _FIELD_NAME: ClassVar[str] = "Text"
    _MIN_LENGTH: ClassVar[int] = 3
    _MAX_LENGTH: ClassVar[int] = 1000

    value: str

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        stripped: str = self.value.strip()

        if not stripped:
            raise ValidationError(field=self._FIELD_NAME, reason="must not be empty")

        if len(stripped) < self._MIN_LENGTH:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must be at least {self._MIN_LENGTH} characters long",
            )

        if len(stripped) > self._MAX_LENGTH:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must not exceed {self._MAX_LENGTH} characters",
            )

        self._set("value", stripped)

    @override
    def __str__(self) -> str:
        return self.value
