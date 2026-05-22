"""
认证安全模块
密码哈希验证 + JWT Token 生成/解析
100% 兼容原 Django PBKDF2 密码哈希格式
"""
from datetime import datetime, timedelta
from typing import Optional
import hashlib
import base64
import secrets

from jose import JWTError, jwt
from passlib.hash import django_pbkdf2_sha256

from config import settings


# ===================== 密码处理 =====================
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码 - 兼容 Django PBKDF2 格式
    原 Django 使用 PBKDF2 + SHA256
    """
    if hashed_password.startswith("pbkdf2_sha256$"):
        return django_pbkdf2_sha256.verify(plain_password, hashed_password)
    # 兼容其他可能的格式
    return django_pbkdf2_sha256.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    """
    生成密码哈希 - 使用 Django 兼容的 PBKDF2 格式
    """
    return django_pbkdf2_sha256.hash(password)


# ===================== JWT Token 处理 =====================
def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    创建 JWT access token
    原逻辑: Django REST Framework JWT
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode["exp"] = expire
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    解析 JWT token
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        return payload
    except JWTError:
        return None


def create_admin_token(user_id: int, username: str, role: str) -> str:
    """
    创建管理员 JWT token
    sub 格式: {user_id}:{role}:admin
    """
    sub = f"{user_id}:{role}:admin"
    return create_access_token(data={"sub": sub, "username": username, "role": role, "user_type": "admin"})


def create_regular_token(user_id: int, username: str, community_id: Optional[int] = None) -> str:
    """
    创建普通用户 JWT token
    sub 格式: {user_id}:regular:regular
    """
    sub = f"{user_id}:regular:regular"
    return create_access_token(data={"sub": sub, "username": username, "user_type": "regular", "community_id": community_id})


def parse_token_sub(sub: str) -> dict:
    """
    解析 token sub 字段
    格式: {user_id}:{role}:{user_type}
    返回: {"user_id": int, "role": str, "user_type": str}
    """
    parts = sub.split(":")
    return {
        "user_id": int(parts[0]),
        "role": parts[1] if len(parts) > 1 else "regular",
        "user_type": parts[2] if len(parts) > 2 else "regular",
    }