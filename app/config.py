from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "团购项目管理系统"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"

    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/groupitem"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
