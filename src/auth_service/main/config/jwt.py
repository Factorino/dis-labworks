from pathlib import Path

from pydantic import Field

from auth_service.main.config.base import BaseConfig


class JWTConfig(BaseConfig):
    algorithm: str = "RS256"
    private_key_path: str = Field(
        default="./.config/secrets/private.pem",
        validation_alias="AUTH_PRIVATE_KEY_PATH",
    )
    public_key_path: str = Field(
        default="./.config/secrets/public.pem",
        validation_alias="AUTH_PUBLIC_KEY_PATH",
    )
    # Where the token is carried on incoming requests.
    header: str = "Authorization"
    scheme: str = "Bearer"
    access_ttl_minutes: int = 15
    refresh_ttl_minutes: int = 7 * 24 * 60

    @property
    def private_key(self) -> str:
        return self._read_key(self.private_key_path)

    @property
    def public_key(self) -> str:
        return self._read_key(self.public_key_path)

    @staticmethod
    def _read_key(raw_path: str) -> str:
        path = Path(raw_path)
        if not path.is_file():
            raise FileNotFoundError(f"JWT key not found at {path}; run `just gen-keys`")
        return path.read_text(encoding="utf-8")
