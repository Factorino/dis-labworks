from datetime import datetime
from typing import Self

from auth_service.application.dto.base import DTO
from auth_service.domain.entities.user import User
from auth_service.domain.entities.user_id import UserId


class UserView(DTO):
    id: UserId
    username: str
    created_at: datetime

    @classmethod
    def from_domain(cls, user: User) -> Self:
        return cls(
            id=user.id,
            username=str(user.username),
            created_at=user.created_at,
        )
