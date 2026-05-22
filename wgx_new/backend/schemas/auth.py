"""
认证相关 Pydantic Schemas
对应原 Django 的认证 views/serializers 逻辑
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ===================== 登录 =====================
class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(..., min_length=1, max_length=150, description="用户名")
    password: str = Field(..., min_length=1, description="密码")


class LoginResponse(BaseModel):
    """登录响应 - 前端期望格式: { access_token, token_type, user }"""
    access_token: str = Field(..., description="JWT 访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
    user: dict = Field(..., description="用户信息 (AdminUserInfo 或 RegularUserInfo 的 dict)")


# ===================== 用户信息 =====================
class AdminUserInfo(BaseModel):
    """管理员用户信息"""
    id: int
    username: str
    email: str = ""
    first_name: str = ""
    last_name: str = ""
    phone: str = ""
    department: str = ""
    role: str = "government"
    avatar: str = ""
    is_superuser: bool = False
    is_staff: bool = False
    is_active: bool = True
    last_login: Optional[datetime] = None
    date_joined: Optional[datetime] = None

    class Config:
        from_attributes = True


class RegularUserInfo(BaseModel):
    """普通居民用户信息"""
    id: int
    username: str
    email: str = ""
    first_name: str = ""
    last_name: str = ""
    phone: str = ""
    id_card: str = ""
    address: str = ""
    community_id: Optional[int] = None
    avatar: str = ""
    is_active: bool = True
    last_login: Optional[datetime] = None
    date_joined: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================== 修改密码 =====================
class ChangePasswordRequest(BaseModel):
    """修改密码请求"""
    old_password: str = Field(..., description="旧密码")
    new_password: str = Field(..., min_length=6, description="新密码")


# ===================== 通用响应 =====================
class TokenPayload(BaseModel):
    """JWT Token 载荷"""
    sub: str = Field(..., description="用户标识 (user_id:role:type)")
    exp: int = Field(..., description="过期时间戳")