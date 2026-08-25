import re
from typing import ClassVar, override

from storage_service.domain.enums import EXTENSION_CONTENT_TYPES, ContentType, FileExtension
from storage_service.domain.errors.base import ValidationError
from storage_service.domain.value_objects.base import ValueObject, value_object


@value_object
class FileName(ValueObject):
    _FIELD_NAME: ClassVar[str] = "FileName"
    _MAX_LENGTH: ClassVar[int] = 255
    _FMT: ClassVar[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

    value: str

    def __post_init__(self) -> None:
        self._validate()

    @property
    def extension(self) -> FileExtension:
        return FileExtension(self.value.rpartition(".")[2].lower())

    @property
    def content_type(self) -> ContentType:
        return EXTENSION_CONTENT_TYPES[self.extension]

    def _validate(self) -> None:
        stripped: str = self.value.strip()

        if not stripped:
            raise ValidationError(field=self._FIELD_NAME, reason="must not be empty")

        if len(stripped) > self._MAX_LENGTH:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must not exceed {self._MAX_LENGTH} characters",
            )

        if not self._FMT.fullmatch(stripped):
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=(
                    "must contain only letters, digits, '.', '_' or '-' and must not be a path"
                ),
            )

        self._validate_extension(stripped)
        self._set("value", stripped)

    def _validate_extension(self, name: str) -> None:
        _, separator, extension = name.rpartition(".")
        if not separator or not extension:
            raise ValidationError(field=self._FIELD_NAME, reason="must have a file extension")

        if extension.lower() not in set(FileExtension):
            allowed: str = ", ".join(sorted(FileExtension))
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"has unsupported extension '{extension}'; allowed: {allowed}",
            )

    @override
    def __str__(self) -> str:
        return self.value
