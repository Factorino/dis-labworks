from collections.abc import Callable, Coroutine
from functools import wraps
import re
from typing import Any, NoReturn

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from patient_service.application.errors.base import (
    AlreadyExistsError,
    InternalError,
    NotFoundError,
)
from patient_service.domain.errors.base import ValidationError
from patient_service.infrastructure.database.models.base import BaseORM


__all__: list[str] = ["handle_sqlalchemy_error", "handle_sqlalchemy_errors"]


# Regex fallback, used only when the driver doesn't expose structured
# diagnostics (see `_extract_table_name` below). Built dynamically from the
# tables actually registered on `BaseORM.metadata`, so no table/entity name is
# ever hardcoded here — adding a new ORM model picks it up automatically.
_KNOWN_TABLE_NAMES: tuple[str, ...] = tuple(BaseORM.metadata.tables.keys())
_TABLE_NAME_PATTERN: re.Pattern[str] | None = (
    re.compile("|".join(re.escape(name) for name in _KNOWN_TABLE_NAMES))
    if _KNOWN_TABLE_NAMES
    else None
)

# Postgres formats FK violations as `...Key (col)=(value) is not present in
# table "other_table".`; pull the offending value out for a more useful
# NotFoundError.uid than a bare `None`.
_FK_VALUE_PATTERN: re.Pattern[str] = re.compile(r"=\(([^)]*)\)\s*is not present")


def _extract_table_name(exception: IntegrityError) -> str | None:
    # Preferred path: psycopg (2 and 3) populate `.diag` from Postgres' own
    # structured error fields (SQLSTATE diagnostics), so `table_name` is exact
    # and doesn't depend on parsing a human-readable message at all.
    diag: str | None = getattr(exception.orig, "diag", None)
    table_name: str | None = getattr(diag, "table_name", None) if diag is not None else None
    if table_name:
        return table_name

    # Fallback for drivers/tests without `.diag` (e.g. sqlite/aiosqlite):
    # search the raw error text for any table name we actually know about.
    # We deliberately don't try to parse the table name out of the
    # constraint name itself (e.g. "uq_patients_last_name") by splitting on
    # "_" — the naming convention's own separators are indistinguishable
    # from underscores that may appear inside table/column names, so that
    # would be ambiguous in general. Matching against known table names
    # sidesteps the ambiguity entirely.
    if _TABLE_NAME_PATTERN is None:
        return None

    match: re.Match[str] | None = _TABLE_NAME_PATTERN.search(str(exception.orig))
    return match.group(0) if match else None


def _entity_name(exception: IntegrityError) -> str:
    table_name: str | None = _extract_table_name(exception)
    if table_name is None:
        return "Resource"

    # Simple heuristic (not a general-purpose singularizer): table names in
    # this project are plain English plurals (e.g. "patients"), so stripping
    # a trailing "s" and capitalizing is enough. If irregular table names are
    # introduced later, replace this with an explicit table -> entity mapping.
    singular: str = table_name.removesuffix("s")
    return singular.capitalize()


def _extract_fk_value(orig_error: str) -> str:
    match: re.Match[str] | None = _FK_VALUE_PATTERN.search(orig_error)
    return match.group(1) if match else "unknown"


def handle_sqlalchemy_error(exception: SQLAlchemyError) -> NoReturn:
    if isinstance(exception, IntegrityError):
        orig_error: str = str(exception.orig).lower()
        entity: str = _entity_name(exception)

        if "uq_" in orig_error or "pk_" in orig_error:
            raise AlreadyExistsError(entity=entity) from exception

        if "fk_" in orig_error:
            fk_value: str = _extract_fk_value(orig_error)
            raise NotFoundError(entity=entity, uid=fk_value) from exception

        if "ck_" in orig_error:
            raise ValidationError(
                field=entity,
                reason="violates database constraint",
            ) from exception

    raise InternalError from exception


def handle_sqlalchemy_errors[**P, R](
    wrapped: Callable[P, Coroutine[Any, Any, R]],
) -> Callable[P, Coroutine[Any, Any, R]]:
    @wraps(wrapped)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await wrapped(*args, **kwargs)
        except SQLAlchemyError as e:
            handle_sqlalchemy_error(e)

    return wrapper
