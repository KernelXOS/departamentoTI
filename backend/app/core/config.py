from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    APP_NAME: str = "PUCE KPI System"
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:3000"

    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = ""
    EMAIL_FROM_NAME: str = "Sistema KPI PUCE TI"
    EMAIL_COORDINADOR: str = ""
    EMAIL_DIRECTIVOS: str = ""

    REPORTS_DIR: str = "/tmp/puce_kpi_reportes"

    class Config:
        env_file = ".env"

settings = Settings()
