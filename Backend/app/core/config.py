# Medical Management System
# app/core/config.py

import importlib
import json
import os
from typing import List, Optional
from urllib.parse import quote_plus


# Dynamically load Pydantic when it is installed.  This keeps the module
# usable in minimal environments and avoids a hard dependency at import time.
PydanticBaseSettings = None
SettingsConfigDict = None

try:
    pydantic_settings = importlib.import_module("pydantic_settings")
    PydanticBaseSettings = getattr(pydantic_settings, "BaseSettings", None)
    SettingsConfigDict = getattr(pydantic_settings, "SettingsConfigDict", None)
except ImportError:
    try:
        pydantic = importlib.import_module("pydantic")
        PydanticBaseSettings = getattr(pydantic, "BaseSettings", None)
    except ImportError:
        pass


if PydanticBaseSettings is not None:
    BaseSettings = PydanticBaseSettings
else:
    # Lightweight fallback for minimal installations that do not provide Pydantic.
    class BaseSettings:
        def __init__(self, **kwargs):
            for name in dir(self.__class__):
                if not name.isupper():
                    continue

                default = getattr(self.__class__, name)
                value = kwargs.get(name, os.getenv(name, default))
                annotation = getattr(self.__class__, "__annotations__", {}).get(name)

                if isinstance(value, str):
                    if annotation is int:
                        value = int(value)
                    elif annotation in (List, list):
                        try:
                            parsed = json.loads(value)
                            value = parsed if isinstance(parsed, list) else value.split(",")
                        except json.JSONDecodeError:
                            value = [item.strip() for item in value.split(",") if item.strip()]

                setattr(self, name, value)


class Settings(BaseSettings):
    PROJECT_NAME: str = "Medical Management System"
    PROJECT_VERSION: str = "1.0.0"

    # Database settings
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "yourpassword"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: str = "5432"
    POSTGRES_DB: str = "medicaldb"
    SQLALCHEMY_DATABASE_URI: Optional[str] = None

    # JWT settings
    JWT_SECRET_KEY: str = "changeme"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # CORS settings
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # Redis settings
    REDIS_HOST: str = "redis://localhost:6379/0"

    if SettingsConfigDict is not None:
        model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8",
            case_sensitive=False,
            extra="ignore",
        )
    elif PydanticBaseSettings is not None:
        class Config:
            env_file = ".env"
            env_file_encoding = "utf-8"
            case_sensitive = False
            extra = "ignore"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.SQLALCHEMY_DATABASE_URI:
            self.SQLALCHEMY_DATABASE_URI = self.build_database_uri()

    def build_database_uri(self) -> str:
        user = quote_plus(str(self.POSTGRES_USER))
        password = quote_plus(str(self.POSTGRES_PASSWORD))
        host = str(self.POSTGRES_SERVER)
        port = str(self.POSTGRES_PORT)
        database = quote_plus(str(self.POSTGRES_DB))
        return f"postgresql://{user}:{password}@{host}:{port}/{database}"


settings = Settings()


    
        








