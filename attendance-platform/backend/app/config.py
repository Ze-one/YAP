from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_prefix='ATTENDANCE_', extra='ignore')
    database_url: str = 'postgresql+asyncpg://attendance:attendance@127.0.0.1:5432/attendance'
    secret_key: str = Field('change-me-with-openssl-rand-hex-32', min_length=16)
    jwt_algorithm: str = 'HS256'
    access_token_minutes: int = 720
    allowed_cidrs: str = '10.10.0.0/16,127.0.0.1/32,::1/128'
    cors_origins: str = 'https://attendance.example.edu,http://localhost:5173'
    attendance_open_minutes: int = 15

@lru_cache
def get_settings() -> Settings:
    return Settings()
