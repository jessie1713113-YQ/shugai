"""
设计模块 Schema
定义规划方案和设计图纸的请求/响应模型
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel


# ==================== 规划方案 Schema ====================

class DesignPlanBase(BaseModel):
    """规划方案基础字段"""
    community_id: int
    title: str
    description: str
    content: Optional[str] = None
    image: Optional[str] = None
    status: Optional[str] = "draft"


class DesignPlanCreate(DesignPlanBase):
    """规划方案创建请求"""
    pass


class DesignPlanUpdate(BaseModel):
    """规划方案更新请求"""
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    image: Optional[str] = None
    status: Optional[str] = None


class DesignPlanResponse(BaseModel):
    """规划方案响应"""
    id: int
    community_id: int
    title: str
    description: str
    content: Optional[str]
    image: Optional[str]
    status: str
    created_by: Optional[int]
    created_at: datetime
    updated_at: Optional[datetime]
    community_name: Optional[str] = None

    class Config:
        from_attributes = True


# ==================== 设计图纸 Schema ====================

class DesignDrawingBase(BaseModel):
    """设计图纸基础字段"""
    project_id: int
    name: str
    drawing_type: str
    file_path: str
    version: Optional[str] = "V1.0"


class DesignDrawingCreate(DesignDrawingBase):
    """设计图纸创建请求"""
    pass


class DesignDrawingUpdate(BaseModel):
    """设计图纸更新请求"""
    name: Optional[str] = None
    drawing_type: Optional[str] = None
    file_path: Optional[str] = None
    version: Optional[str] = None


class DesignDrawingResponse(BaseModel):
    """设计图纸响应"""
    id: int
    project_id: int
    name: str
    drawing_type: str
    file_path: str
    version: str
    upload_date: datetime
    uploaded_by: Optional[int]
    project_name: Optional[str] = None

    class Config:
        from_attributes = True