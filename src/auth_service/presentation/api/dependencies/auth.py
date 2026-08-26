from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


# Documentation only: authentication itself happens in the interactors, through
# IIdentityProvider. This dependency exists so that protected routes advertise the
# bearer scheme in OpenAPI and Swagger UI renders its "Authorize" button; it never
# rejects a request on its own (hence auto_error=False).
_bearer_scheme = HTTPBearer(auto_error=False, description="JWT access token")

BearerToken = Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)]
