"""Application configuration loaded from environment variables."""

import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Application
    app_name: str = "GroupItem"
    app_env: str = "development"
    debug: bool = True
    app_secret_key: str = "change-me-to-a-random-string"

    # Database
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "groupitem"
    db_password: str = "your_password"
    db_name: str = "groupitem"

    # JWT
    jwt_secret_key: str = "change-me-to-another-random-string"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:5174"]

    model_config = {"env_file": None, "case_sensitive": False}

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )


settings = Settings()

# Debug: print JWT key being used (remove in production)
print(f"[CONFIG] JWT_SECRET_KEY loaded: {settings.jwt_secret_key[:10]}...")
print(f"[CONFIG] DB_HOST: {settings.db_host}")
