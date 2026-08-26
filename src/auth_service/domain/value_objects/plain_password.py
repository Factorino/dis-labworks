from dataclasses import field
from typing import ClassVar, override

from auth_service.domain.errors.base import ValidationError
from auth_service.domain.value_objects.base import ValueObject, value_object


@value_object
class PlainPassword(ValueObject):
    _FIELD_NAME: ClassVar[str] = "Password"
    _MIN_LENGTH: ClassVar[int] = 8

    value: str = field(repr=False)

    def __post_init__(self) -> None:
        if len(self.value) < self._MIN_LENGTH:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must be at least {self._MIN_LENGTH} characters long",
            )

    @override
    def __str__(self) -> str:
        return "*" * len(self.value)
