from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Gemini
    GEMINI_API_KEY: str = "your-gemini-api-key"
    GEMINI_MODEL: str = "gemini-1.5-pro"

    # Supabase
    SUPABASE_URL: str = "https://your-project.supabase.co"
    SUPABASE_KEY: str = "your-supabase-anon-key"
    SUPABASE_SERVICE_KEY: str = "your-supabase-service-key"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    CACHE_TTL_SECONDS: int = 3600  # 1 hour default

    # JWT (for verifying Supabase tokens)
    JWT_SECRET: str = "your-supabase-jwt-secret"
    JWT_ALGORITHM: str = "HS256"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    settings = Settings()
    print("\n====== DEBUG CONFIG ======")
    print("URL:", settings.SUPABASE_URL)
    print("SERVICE KEY:", settings.SUPABASE_SERVICE_KEY)
    print("KEY LENGTH:", len(settings.SUPABASE_SERVICE_KEY))
    print("==========================\n")
    return settings