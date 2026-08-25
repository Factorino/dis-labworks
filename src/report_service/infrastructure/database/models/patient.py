from datetime import datetime
from typing import Any
import uuid

from sqlalchemy import UUID, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from report_service.infrastructure.database.models.base import BaseORM


class PatientORM(BaseORM):
    __tablename__: Any = "patients"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    full_name: Mapped[str] = mapped_column(
        String(300),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    diagnosis: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )
    treatment: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    admission_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    discharge_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
