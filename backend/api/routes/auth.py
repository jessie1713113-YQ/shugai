"""
认证 API 路由
对应原 Django 的 login/logout/me/change_password 等认证接口
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import AdminUser, RegularUser
from schemas.auth import LoginRequest, AdminUserInfo, RegularUserInfo, ChangePasswordRequest
from auth import (
    verify_password, hash_password,
    create_admin_token, create_regular_token,
    get_current_user, require_admin, require_regular_user,
)
from middleware import rate_limit_login
from utils import success_response

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login")
def login(request: LoginRequest, db: Session = Depends(get_db), _rate_limited: None = Depends(rate_limit_login)):
    """
    用户登录 - 同时支持管理员和普通用户
    原逻辑: wgx/backend/views.py -> user_login
    返回格式: {success, message, data: {access_token, token_type, user}}
    """
    username = request.username.strip()
    password = request.password

    # 1. 先尝试管理员登录
    admin_user = db.query(AdminUser).filter(AdminUser.username == username).first()
    if admin_user:
        if not admin_user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号已禁用")
        if not verify_password(password, admin_user.password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码错误")
        token = create_admin_token(admin_user.id, admin_user.username, admin_user.role)
        login_data = {
            "access_token": token,
            "token_type": "bearer",
            "user": AdminUserInfo(
                id=admin_user.id,
                username=admin_user.username,
                role=admin_user.role,
                is_superuser=admin_user.is_superuser,
                phone=admin_user.phone or "",
            ).model_dump(),
        }
        return success_response("登录成功", login_data)

    # 2. 再尝试普通用户登录
    regular_user = db.query(RegularUser).filter(RegularUser.username == username).first()
    if regular_user:
        if not regular_user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号已禁用")
        if not verify_password(password, regular_user.password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码错误")
        token = create_regular_token(regular_user.id, regular_user.username, regular_user.community_id)
        login_data = {
            "access_token": token,
            "token_type": "bearer",
            "user": RegularUserInfo(
                id=regular_user.id,
                username=regular_user.username,
                community_id=regular_user.community_id,
                phone=regular_user.phone or "",
            ).model_dump(),
        }
        return success_response("登录成功", login_data)

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")


@router.get("/me")
def get_me(user_info: dict = Depends(get_current_user)):
    """
    获取当前登录用户信息
    原逻辑: wgx/backend/views.py -> user_info
    """
    user = user_info["user"]
    user_type = user_info["user_type"]

    if user_type == "admin":
        return {
            "success": True,
            "user_type": "admin",
            "data": AdminUserInfo(
                id=user.id,
                username=user.username,
                role=user.role,
                is_superuser=user.is_superuser,
                phone=user.phone or "",
            ).model_dump(),
        }

    return {
        "success": True,
        "user_type": "regular",
        "data": RegularUserInfo(
            id=user.id,
            username=user.username,
            community_id=user.community_id,
            phone=user.phone or "",
        ).model_dump(),
    }


@router.post("/change-password")
def change_password(
    request: ChangePasswordRequest,
    user_info: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    修改密码
    原逻辑: wgx/backend/views.py -> change_password
    """
    user = user_info["user"]

    if not verify_password(request.old_password, user.password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误")

    user.password = hash_password(request.new_password)
    db.commit()

    return {"success": True, "message": "密码修改成功"}


@router.post("/logout")
def logout():
    """
    登出 (无状态，仅返回成功)
    原逻辑: Django session 清除 -> 改为 JWT 无状态
    """
    return {"success": True, "message": "已登出"}