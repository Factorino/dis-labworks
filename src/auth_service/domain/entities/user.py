from datetime import datetime

from auth_service.domain.entities.base import Entity, entity
from auth_service.domain.entities.user_id import UserId
from auth_service.domain.types import PasswordHash
from auth_service.domain.value_objects.username import Username


__all__: list[str] = ["User", "UserId"]


@entity
class User(Entity[UserId]):
    username: Username
    password_hash: PasswordHash
    created_at: datetime
