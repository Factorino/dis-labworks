from datetime import datetime
from typing import Any

from sqlalchemy import UUID, DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.enums import PatientStatus
from patient_service.infrastructure.database.models.base import BaseORM


class PatientORM(BaseORM):
    __tablename__: Any = "patients"

    id: Mapped[PatientId] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    full_name: Mapped[str] = mapped_column(
        String(300),
        nullable=False,
    )

    status: Mapped[PatientStatus] = mapped_column(
        Enum(
            PatientStatus,
            name="patient_status",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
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
