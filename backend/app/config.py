from pydantic import BaseModel
import os


class Settings(BaseModel):
    """Application settings loaded from environment variables."""
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./scamsaathi.db")
    app_env: str = os.getenv("APP_ENV", "dev")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "")
    llm_model: str = os.getenv("LLM_MODEL", "")


settings = Settings()