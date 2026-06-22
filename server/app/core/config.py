# Purpose: Define project settings, DB/storage config, env variables
import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database settings
    DB_HOST: str = "172.16.253.19"
    DB_PORT: str = "6666"
    DB_NAME: str = "kfg_idempiere"
    DB_USER: str = "adempiere"
    DB_PASSWORD: str = "adempiere"
    
    # Application settings
    APP_NAME: str = "FastAPI Project"
    DEBUG: bool = False
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    
    @property
    def DATABASE_URL(self) -> str:
        """Construct database URL from individual components"""
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()