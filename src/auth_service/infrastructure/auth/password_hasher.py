from typing import ClassVar, override

import bcrypt

from auth_service.application.errors.password import PasswordTooLongError
from auth_service.application.interfaces.auth.password_hasher import IPasswordHasher
from auth_service.domain.types import PasswordHash
from auth_service.domain.value_objects.plain_password import PlainPassword


class BcryptPasswordHasher(IPasswordHasher):
    # bcrypt silently truncates anything past 72 bytes, so reject it outright
    # instead of letting two different passwords hash to the same value.
    _MAX_BYTES: ClassVar[int] = 72

    @override
    def hash(self, password: PlainPassword) -> PasswordHash:
        password_bytes: bytes = password.value.encode()
        if len(password_bytes) > self._MAX_BYTES:
            raise PasswordTooLongError(max_bytes=self._MAX_BYTES)

        return PasswordHash(bcrypt.hashpw(password_bytes, bcrypt.gensalt()))

    @override
    def verify(self, password: PlainPassword, hashed: PasswordHash) -> bool:
        try:
            return bcrypt.checkpw(password.value.encode(), hashed)
        except (ValueError, TypeError):
            return False
