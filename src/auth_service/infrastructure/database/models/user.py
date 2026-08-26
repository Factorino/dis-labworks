from datetime import datetime
from typing import Any

from sqlalchemy import UUID, DateTime, LargeBinary, String
from sqlalchemy.orm import Mapped, mapped_column

from auth_service.domain.entities.user_id import UserId
from auth_service.domain.types import PasswordHash
from auth_service.infrastructure.database.models.base import BaseORM


class UserORM(BaseORM):
    __tablename__: Any = "users"

    id: Mapped[UserId] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    username: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )

    password_hash: Mapped[PasswordHash] = mapped_column(
        LargeBinary,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
