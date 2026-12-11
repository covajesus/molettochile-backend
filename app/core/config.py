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
    storefront_base_url: str = "http://localhost:5173"
    public_api_base_url: str = "http://127.0.0.1:9894/api/v1"
    payment_gateway_flex_api_key: str = "mKaTZ4yBm3rVFapqNctziKCvXsjD6fDO"
    payment_gateway_flex_orders_url_sandbox: str = (
        "https://api-pasarela-sandbox.mcdesaqa.cl/payment-gateway/v1/orders"
    )
    payment_gateway_flex_orders_url_live: str = (
        "https://api.pasarela.multicaja.cl/payment-gateway/v1/orders"
    )
    payment_gateway_flex_script_url_sandbox: str = (
        "https://sandbox.mcdesaqa.cl/pagos/checkout-flex/v1/main.min.js"
    )
    payment_gateway_flex_script_url_live: str = "https://klap.cl/pagos/checkout-flex/v1/main.min.js"
    payment_gateway_flex_methods: str = "tarjetas"
    payment_gateway_flex_enabled: bool = True
    payment_gateway_flex_sandbox: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


settings = Settings()
