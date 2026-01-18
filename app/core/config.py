from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str
    ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    # LLM
    LLM_PROVIDER: str = "gemini"
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-1.0-pro"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"

    DATABASE_URL: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
