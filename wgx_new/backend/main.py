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

# ===================== 静态文件挂载 =====================
# 对应 Django STATIC_URL 和 MEDIA_URL
settings.STATIC_ROOT.mkdir(parents=True, exist_ok=True)
settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)

# ===================== API 路由注册 =====================
from api import routers
for router in routers:
    app.include_router(router)

# ===================== 静态文件挂载（可选） =====================
try:
    app.mount("/static", StaticFiles(directory=str(settings.STATIC_ROOT)), name="static")
except Exception:
    pass  # 开发模式下静态目录可能不存在

try:
    app.mount("/media", StaticFiles(directory=str(settings.MEDIA_ROOT)), name="media")
except Exception:
    pass

# ===================== 健康检查 =====================
@app.get("/api/health", tags=["系统"])
def health_check():
    """健康检查端点"""
    return {"status": "ok", "project": settings.PROJECT_NAME}


@app.get("/")
def root():
    """根路径"""
    return {"message": f"Welcome to {settings.PROJECT_NAME} API", "version": "2.0.0"}
