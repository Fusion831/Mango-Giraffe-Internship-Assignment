from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application-wide settings loaded from environment variables/files."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    DATABASE_URL: str

    SETU_BASE_URL: str
    SETU_CLIENT_ID: str
    SETU_CLIENT_SECRET: str
    SETU_PRODUCT_INSTANCE_ID: str

    @property
    def setu_headers(self) -> dict[str, str]:
        """Get authentication headers required for the Setu API."""
        return {
            "x-client-id": self.SETU_CLIENT_ID,
            "x-client-secret": self.SETU_CLIENT_SECRET,
            "x-product-instance-id": self.SETU_PRODUCT_INSTANCE_ID,
        }


settings = Settings()
