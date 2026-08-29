"""
Step 1 concept: FastAPI apps need configuration (DB url, secrets, API keys).
We centralize it here using pydantic-settings so every other file just does:
    from app.config import settings
    settings.SECRET_KEY
instead of scattering os.environ.get() calls everywhere.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://trippilot_user:trippilot_pass@localhost:5432/trippilot"

    # Auth / JWT
    SECRET_KEY: str = "dev-secret-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # AI
    GEMINI_API_KEY: str = ""

    # External APIs
    WEATHER_API_KEY: str = ""
    PLACES_API_KEY: str = ""

    # Misc
    FRONTEND_URL: str = "http://127.0.0.1:5500"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
