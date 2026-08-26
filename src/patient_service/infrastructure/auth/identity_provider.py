from typing import override

import structlog

from patient_service.application.errors.auth import MissingCredentialsError
from patient_service.application.interfaces.auth import (
    AuthenticatedUser,
    IAccessTokenVerifier,
    IIdentityProvider,
)


class HTTPIdentityProvider(IIdentityProvider):
    def __init__(
        self,
        authorization: str | None,
        scheme: str,
        verifier: IAccessTokenVerifier,
    ) -> None:
        self._authorization: str | None = authorization
        self._scheme: str = scheme
        self._verifier: IAccessTokenVerifier = verifier
        self._user: AuthenticatedUser | None = None

    @override
    async def get_user(self) -> AuthenticatedUser:
        if self._user is None:
            self._user = self._verifier.verify(self._token)
            # Every log line for the rest of the request carries the caller, next
            # to the trace id bound by TracingMiddleware.
            structlog.contextvars.bind_contextvars(user_id=str(self._user.id))

        return self._user

    @property
    def _token(self) -> str:
        prefix: str = f"{self._scheme} "
        if self._authorization is None or not self._authorization.startswith(prefix):
            raise MissingCredentialsError(scheme=self._scheme)

        return self._authorization.removeprefix(prefix).strip()
