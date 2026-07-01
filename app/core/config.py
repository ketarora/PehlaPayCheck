from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "PehlaPaycheck"
    financial_year: str = "2025-26"
    debug: bool = False

    database_url: str = "postgresql+asyncpg://pehla:pehla@localhost:5432/pehlapaycheck"
    database_url_sync: str = "postgresql://pehla:pehla@localhost:5432/pehlapaycheck"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536

    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    rag_top_k: int = 4
    rag_min_score: float = 0.30


settings = Settings()
