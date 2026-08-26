from pathlib import Path

from pydantic import Field

from gateway_service.main.config.base import BaseConfig


class AuthConfig(BaseConfig):
    algorithm: str = "RS256"
    # Only the public half: this service verifies tokens, it never issues them.
    public_key_path: str = Field(
        default="./.config/secrets/public.pem",
        validation_alias="AUTH_PUBLIC_KEY_PATH",
    )
    header: str = "Authorization"
    scheme: str = "Bearer"

    @property
    def public_key(self) -> str:
        path = Path(self.public_key_path)
        if not path.is_file():
            raise FileNotFoundError(f"JWT public key not found at {path}; run `just gen-keys`")
        return path.read_text(encoding="utf-8")
