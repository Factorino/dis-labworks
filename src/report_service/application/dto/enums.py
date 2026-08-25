from enum import StrEnum


class PatientStatus(StrEnum):
    ADMITTED = "admitted"
    DISCHARGED = "discharged"


class ContentType(StrEnum):
    CSV = "text/csv"
