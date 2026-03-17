from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "x_posts"

    # Embeddings
    embedding_model: str = "all-MiniLM-L6-v2"

    # Scraping — session/credentials/headless are managed by x_scraper's own config
    target_username: str | None = None
    hours_lookback: int = 4

    # Admin API
    admin_host: str = "0.0.0.0"
    admin_port: int = 8004
    admin_api_key: str = "changeme"  # Override in production via ADMIN_API_KEY env var

    # Chunking
    chunk_size: int = 500


settings = Settings()
