"""
认证依赖注入模块
对应原 Django 的认证中间件 + 权限装饰器
包括: login_required, superuser_required, role_required 等
迁移自 wgx/backend/views.py 中的 @login_required 等装饰器逻辑
"""
from typing import Optional, Callable
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import get_db
from models import AdminUser, RegularUser
from auth.security import decode_access_token, parse_token_sub


# HTTP Bearer 认证方案
security_scheme = HTTPBearer(auto_error=False)


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db),
) -> Optional[dict]:
    """
    获取当前请求用户 (可选，不强制要求登录)
    返回 dict: {"user": AdminUser|RegularUser, "user_type": "admin"|"regular", "role": str}
    """
    if not credentials:
        return None
    payload = decode_access_token(credentials.credentials)
    if not payload:
        return None
    sub_data = parse_token_sub(payload.get("sub", ""))
    user_id = sub_data["user_id"]
    user_type = sub_data["user_type"]

    if user_type == "admin":
        user = db.query(AdminUser).filter(AdminUser.id == user_id, AdminUser.is_active == True).first()
    else:
        user = db.query(RegularUser).filter(RegularUser.id == user_id, RegularUser.is_active == True).first()

    if not user:
        return None

    return {"user": user, "user_type": user_type, "role": sub_data.get("role", "regular")}


# ===================== 必选认证依赖 =====================
async def get_current_user(
    user_info: Optional[dict] = Depends(get_current_user_optional),
) -> dict:
    """
    获取当前登录用户 (必须登录)
    对应原 @login_required 装饰器
    """
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未登录或登录已过期",
        )
    return user_info


# ===================== 角色权限依赖 =====================
def require_admin(user_info: dict = Depends(get_current_user)) -> dict:
    """
    要求管理员身份
    对应原 @role_required(['admin', 'government', 'company', 'operation']) 泛化
    """
    if user_info["user_type"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )
    return user_info


def require_superuser(user_info: dict = Depends(get_current_user)) -> dict:
    """
    要求超级管理员身份
    对应原 @superuser_required
    """
    if user_info["user_type"] != "admin" or not user_info["user"].is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要超级管理员权限",
        )
    return user_info


def require_role(*allowed_roles: str) -> Callable:
    """
    角色权限装饰器工厂
    对应原 @role_required(['admin', 'government'])
    用法: Depends(require_role("admin", "government"))
    """
    async def role_checker(user_info: dict = Depends(get_current_user)) -> dict:
        if user_info["user_type"] != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="需要管理员权限",
            )
        user_role = getattr(user_info["user"], "role", "")
        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"需要以下角色之一: {', '.join(allowed_roles)}",
            )
        return user_info
    return role_checker


def require_regular_user(user_info: dict = Depends(get_current_user)) -> dict:
    """
    要求普通居民用户身份
    对应原 @login_required (针对 RegularUser 的视图)
    """
    if user_info["user_type"] != "regular":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要居民用户身份",
        )
    return user_info


# ===================== 获取当前用户ID (便捷) =====================
async def get_current_admin_id(
    user_info: dict = Depends(require_admin),
) -> int:
    """获取当前管理员用户ID"""
    return user_info["user"].id


async def get_current_regular_id(
    user_info: dict = Depends(require_regular_user),
) -> int:
    """获取当前普通用户ID"""
    return user_info["user"].id