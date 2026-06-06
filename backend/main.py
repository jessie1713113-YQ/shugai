"""
FastAPI 应用主入口
对应原 Django 的 wsgi.py + urls.py + settings.py 组合功能
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from database import engine, Base
from middleware import RequestLoggingMiddleware

# ===================== 生命周期 =====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭时的生命周期管理"""
    # 启动时：确保数据库表存在（不自动创建迁移，仅检查）
    # 生产环境请使用 Alembic 迁移
    yield
    # 关闭时：释放引擎连接池
    engine.dispose()


# ===================== 创建应用 =====================
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="2.0.0",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# ===================== CORS 中间件 =====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===================== 请求日志中间件 =====================
app.add_middleware(RequestLoggingMiddleware)

# ===================== 静态文件挂载 =====================
# 对应 Django STATIC_URL 和 MEDIA_URL
settings.STATIC_ROOT.mkdir(parents=True, exist_ok=True)
settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)

# ===================== API 路由注册 =====================
from api import routers
for router in routers:
    app.include_router(router)

# ===================== 静态文件挂载（可选） =====================
import logging
_logger = logging.getLogger("uvicorn")

for _mount_path, _mount_dir, _mount_name in [
    ("/static", settings.STATIC_ROOT, "static"),
    ("/media", settings.MEDIA_ROOT, "media"),
]:
    try:
        if _mount_dir.exists() and _mount_dir.is_dir():
            app.mount(_mount_path, StaticFiles(directory=str(_mount_dir)), name=_mount_name)
        else:
            _logger.warning("静态目录 %s 不存在，跳过挂载 %s", _mount_dir, _mount_path)
    except Exception as exc:
        _logger.error("挂载静态目录 %s 失败: %s", _mount_path, exc)

# ===================== 健康检查 =====================
@app.get("/api/health", tags=["系统"])
def health_check():
    """健康检查端点"""
    return {"status": "ok", "project": settings.PROJECT_NAME}


@app.get("/")
def root():
    """根路径"""
    return {"message": f"Welcome to {settings.PROJECT_NAME} API", "version": "2.0.0"}
