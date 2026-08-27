import os
from typing import List, Optional
from pydantic import BaseModel, Field

# Load .env file manually if it exists to populate os.environ before Settings class initialization
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

class Settings(BaseModel):
    ENVIRONMENT: str = Field(default_factory=lambda: os.getenv("ENVIRONMENT", "development"))
    SECRET_KEY: str = Field(default_factory=lambda: os.getenv("SECRET_KEY", "supersecretjwtkeythatshouldbechangedinproduction123456!"))
    ALGORITHM: str = Field(default_factory=lambda: os.getenv("ALGORITHM", "HS256"))
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default_factory=lambda: int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440")))

    DATABASE_URL: str = Field(default_factory=lambda: os.getenv("DATABASE_URL", "postgresql://postgres:postgrespassword@localhost:5432/medikiosk"))
    TEST_DATABASE_URL: str = Field(default_factory=lambda: os.getenv("TEST_DATABASE_URL", "sqlite:///./test.db"))

    REDIS_URL: str = Field(default_factory=lambda: os.getenv("REDIS_URL", "redis://localhost:6379/0"))

    # Claude/Anthropic API
    ANTHROPIC_API_KEY: Optional[str] = Field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY"))

    # Bhashini API Configuration
    BHASHINI_API_KEY: Optional[str] = Field(default_factory=lambda: os.getenv("BHASHINI_API_KEY"))
    BHASHINI_USER_ID: Optional[str] = Field(default_factory=lambda: os.getenv("BHASHINI_USER_ID"))
    BHASHINI_ULCA_API_KEY: Optional[str] = Field(default_factory=lambda: os.getenv("BHASHINI_ULCA_API_KEY"))

    # CORS Origins (allow development ports for kiosk and doctor portal)
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173", # standard Vite port for kiosk
        "http://localhost:5174", # standard Vite port for doctor portal
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
    ]

# Global settings instance
settings = Settings()
