from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    GATEWAY_HOST: str = "0.0.0.0"
    GATEWAY_PORT: int = 8000

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"

    LOGIN_SERVICE_URL: str
    EMPLOYEE_SERVICE_URL: str
    INVOICE_SERVICE_URL: str
    BILLING_SERVICE_URL: str

    CORS_ORIGINS: str = "http://localhost:5167"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]


settings = Settings()