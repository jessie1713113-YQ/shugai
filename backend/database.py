"""
数据库引擎与会话管理
基于 SQLAlchemy 2.0+，对应原 Django ORM 数据库连接配置
表结构由 models/ 模块声明，此处仅负责引擎创建和会话提供
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from config import settings

# 创建数据库引擎
# echo=settings.DEBUG 可在开发时打印 SQL
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,          # 连接池健康检查
    pool_recycle=3600,           # 连接回收时间
    connect_args={
        "charset": settings.DB_CHARSET,
        "sql_mode": settings.DB_SQL_MODE,
    } if "mysql" in settings.DB_ENGINE else {},
)

# 会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ORM 基类 (对应 Django models.Model)
class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI 依赖注入：每次请求获取独立数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()