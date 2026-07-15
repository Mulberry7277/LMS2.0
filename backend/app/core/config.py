from pydantic_settings import BaseSettings
from typing import Optional
import os

# 动态计算数据库路径：项目根目录/data/lms.db
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)
DEFAULT_DB_URL = f"sqlite:///{os.path.join(DATA_DIR, 'lms.db')}"


class Settings(BaseSettings):
    DB_URL: str = DEFAULT_DB_URL
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    
    class Config:
        env_file = ".env"


settings = Settings()
