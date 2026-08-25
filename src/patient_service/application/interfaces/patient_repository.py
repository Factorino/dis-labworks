from abc import abstractmethod
from typing import Protocol

from patient_service.domain.entities.patient import Patient, PatientId
from patient_service.domain.enums import PatientStatus


class IPatientRepository(Protocol):
    @abstractmethod
    async def find_by_id(self, id: PatientId) -> Patient | None: ...

    @abstractmethod
    async def list(self, status: PatientStatus | None = None) -> list[Patient]: ...

    @abstractmethod
    async def add(self, patient: Patient) -> None: ...

    @abstractmethod
    async def update(self, patient: Patient) -> None: ...

    @abstractmethod
    async def delete(self, patient: Patient) -> None: ...

    @abstractmethod
    async def count_by_status(self, status: PatientStatus) -> int: ...
