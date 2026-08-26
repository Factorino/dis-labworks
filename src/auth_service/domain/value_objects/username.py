import re
from typing import ClassVar, override

from auth_service.domain.errors.base import ValidationError
from auth_service.domain.value_objects.base import ValueObject, value_object


@value_object
class Username(ValueObject):
    _FIELD_NAME: ClassVar[str] = "Username"
    _MIN_LENGTH: ClassVar[int] = 3
    _MAX_LENGTH: ClassVar[int] = 50
    _FMT: ClassVar[re.Pattern[str]] = re.compile(r"^[a-zA-Z0-9_.-]+$")

    value: str

    def __post_init__(self) -> None:
        stripped: str = self.value.strip()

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

        if not self._FMT.match(stripped):
            raise ValidationError(
                field=self._FIELD_NAME,
                reason="may only contain letters, digits, '_', '.' and '-'",
            )

        self._set("value", stripped.lower())

    @override
    def __str__(self) -> str:
        return self.value
