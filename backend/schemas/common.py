"""
通用 Pydantic Schemas
分页、响应包装、统计数据等
"""
from pydantic import BaseModel, Field
from typing import Generic, TypeVar, List, Optional

T = TypeVar("T")


# ===================== 分页 =====================
class PaginationParams(BaseModel):
    """分页查询参数"""
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=10, ge=1, le=100, description="每页数量")


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应"""
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")
    items: List[T] = Field(default_factory=list, description="数据列表")


# ===================== 通用响应 =====================
class MessageResponse(BaseModel):
    """通用消息响应"""
    success: bool = True
    message: str = ""
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    message: str = ""
    detail: Optional[str] = None


# ===================== 统计 =====================
class StatItem(BaseModel):
    """统计项"""
    name: str = Field(..., description="统计项名称")
    value: int = Field(default=0, description="统计值")


class DashboardStats(BaseModel):
    """仪表盘统计数据"""
    total_communities: int = 0
    total_projects: int = 0
    in_progress_projects: int = 0
    completed_projects: int = 0
    total_fund: float = 0.0
    total_residents: int = 0