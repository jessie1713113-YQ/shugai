"""API 路由聚合器"""
from .routes import auth_router, community_router, management_router, feedback_router, design_router

# 导出所有路由器供 main.py 注册
routers = [auth_router, community_router, management_router, feedback_router, design_router]
