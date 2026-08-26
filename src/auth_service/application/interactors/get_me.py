from typing import TYPE_CHECKING, override

from auth_service.application.dto.base import DTO
from auth_service.application.dto.views.user import UserView
from auth_service.application.interfaces.auth.identity_provider import IIdentityProvider
from auth_service.application.interfaces.interactor import Interactor


if TYPE_CHECKING:
    from auth_service.domain.entities.user import User


class GetMeResponse(DTO):
    user: UserView


class GetMe(Interactor[None, GetMeResponse]):
    def __init__(self, identity_provider: IIdentityProvider) -> None:
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: None = None) -> GetMeResponse:
        user: User = await self._idp.get_current_user()
        return GetMeResponse(user=UserView.from_domain(user))
