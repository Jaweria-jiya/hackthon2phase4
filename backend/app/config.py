from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Phase II: Authentication and Database
    BETTER_AUTH_SECRET: str
    DATABASE_URL: str
    CORS_ORIGINS: str = "http://localhost:3000"

    # Phase III: OpenAI Configuration
    OPENAI_API_KEY: str
    OPENAI_DEFAULT_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_MAX_RETRIES: int = 3
    OPENAI_TIMEOUT: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
