from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Moletto API"
    secret_key: str = "moletto-dev-secret-change-me"
    algorithm: str = "HS256"
    access_token_minutes: int = 720
    database_url: str = "sqlite:///./moletto.db"
    host: str = "127.0.0.1"
    port: int = 9894
    admin_email: str = "admin@moletto.cl"
    admin_password: str = "moletto123"
    admin_name: str = "Administración Moletto"
    cors_origins: str = "http://localhost:5173,http://localhost:5174"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


settings = Settings()
