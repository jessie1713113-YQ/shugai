"""
工具函数模块
分页辅助、响应格式化、文件处理
对应原 Django 项目中的 utils/helpers
"""
from typing import List, Any, Optional
from math import ceil
from fastapi import UploadFile, File
from pathlib import Path
import uuid
import os

from config import settings


# ===================== 分页辅助 =====================
def paginate(items: List[Any], total: int, page: int, page_size: int) -> dict:
    """
    分页响应构造
    对应原 Django REST Framework 的 PageNumberPagination
    """
    total_pages = ceil(total / page_size) if page_size > 0 else 1
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": items,
    }


def get_pagination_offset(page: int, page_size: int) -> int:
    """计算查询偏移量"""
    return (page - 1) * page_size


# ===================== 响应格式化 =====================
def success_response(message: str = "操作成功", data: Any = None) -> dict:
    """
    成功响应格式
    对应原 Django JsonResponse 的成功模式
    """
    result = {"success": True, "message": message}
    if data is not None:
        result["data"] = data
    return result


def error_response(message: str = "操作失败", detail: Optional[str] = None) -> dict:
    """
    错误响应格式
    对应原 Django JsonResponse 的错误模式
    """
    result = {"success": False, "message": message}
    if detail:
        result["detail"] = detail
    return result


# ===================== 文件处理 =====================
def generate_filename(original_filename: str) -> str:
    """
    生成唯一文件名
    保留原始扩展名
    """
    ext = Path(original_filename).suffix
    return f"{uuid.uuid4().hex}{ext}"


def get_upload_path(sub_dir: str, filename: str) -> Path:
    """
    获取文件上传路径
    对应原 Django MEDIA_ROOT 路径逻辑
    """
    upload_dir = Path(settings.MEDIA_ROOT) / sub_dir
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir / filename


async def save_upload_file(upload_file: UploadFile, sub_dir: str) -> str:
    """
    保存上传文件并返回相对路径
    对应原 Django FileField 的 upload_to 逻辑
    """
    new_filename = generate_filename(upload_file.filename or "unknown")
    file_path = get_upload_path(sub_dir, new_filename)

    content = await upload_file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    return f"{sub_dir}/{new_filename}"


# ===================== 数据转换 =====================
def model_to_dict(instance, exclude_fields: Optional[set] = None) -> dict:
    """
    ORM 实例转换为字典
    类似原 Django model_to_dict
    """
    if exclude_fields is None:
        exclude_fields = set()

    result = {}
    for column in instance.__table__.columns:
        col_name = column.name
        if col_name not in exclude_fields:
            result[col_name] = getattr(instance, col_name, None)
    return result


def update_model_instance(instance, data: dict):
    """
    更新 ORM 实例字段
    只更新 data 中提供的字段
    """
    for key, value in data.items():
        if value is not None and hasattr(instance, key):
            setattr(instance, key, value)
    return instance