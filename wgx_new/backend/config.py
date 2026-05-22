"""
应用配置管理
基于 Pydantic Settings，映射原 Django settings.py 中的所有配置项
"""
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # ===================== 基础路径 =====================
    BASE_DIR: Path = Path(__file__).resolve().parent
    PROJECT_NAME: str = "老旧小区改造管理系统"

    # ===================== 安全配置 =====================
    SECRET_KEY: str = "django-insecure-t7ul&v1=+4vi@l(p0lng$p)%@*ru6kyvpiu$=z3yv!_++r!pp^"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 天 (原 SESSION_COOKIE_AGE = 604800 秒)

    # ===================== 调试 =====================
    DEBUG: bool = True
    ALLOWED_HOSTS: list = ["*"]

    # ===================== 数据库 =====================
    # MySQL 连接 (原 DATABASES['default'] 配置)
    DB_ENGINE: str = "mysql+pymysql"
    DB_NAME: str = "old_community_renewal"
    DB_USER: str = "root"
    DB_PASSWORD: str = "tc1313113"
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_CHARSET: str = "utf8mb4"
    DB_SQL_MODE: str = "STRICT_TRANS_TABLES"

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"{self.DB_ENGINE}://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            f"?charset={self.DB_CHARSET}"
        )

    # ===================== 静态文件 / 媒体文件 =====================
    STATIC_URL: str = "/static/"
    STATIC_ROOT: Path = BASE_DIR / "staticfiles"
    STATICFILES_DIRS: list = [BASE_DIR / "static"]

    MEDIA_URL: str = "/media/"
    MEDIA_ROOT: Path = BASE_DIR / "media"

    FILE_UPLOAD_MAX_MEMORY_SIZE: int = 100 * 1024 * 1024  # 100MB

    # ===================== CIM 配置 =====================
    CIM_MODEL_MAX_SIZE: int = 50  # MB

    # ===================== DeepSeek AI 配置 =====================
    DEEPSEEK_API_KEY: str = "sk-3e2dab04e33a4053a9438c0a9d58419e"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"

    # ===================== CORS =====================
    CORS_ORIGINS: list = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # ===================== 分页 =====================
    PAGE_SIZE: int = 10

    # ===================== 国际化 =====================
    TIME_ZONE: str = "Asia/Shanghai"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()