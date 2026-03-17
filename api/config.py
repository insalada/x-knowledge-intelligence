from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "x_posts"

    # PostgreSQL
    postgres_url: str = "postgresql+asyncpg://xrag:xrag@localhost:5432/xrag"

    # JWT
    secret_key: str = "changeme-override-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Server
    api_host: str = "0.0.0.0"
    api_port: int = 8001


settings = Settings()
