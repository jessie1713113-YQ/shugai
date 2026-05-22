"""
社区核心业务 Pydantic Schemas
严格匹配 MySQL 数据库实际列名
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date


# ===================== 小区 Community =====================
# DB 实际列: id, name, address, build_year, cim_model_file, description, created_at, updated_at
class CommunityBase(BaseModel):
    """小区基础字段（匹配 DB 列）"""
    name: str = Field(..., max_length=100, description="小区名称")
    address: str = Field(default="", max_length=255, description="小区地址")
    build_year: Optional[int] = Field(None, description="建成年份")
    cim_model_file: str = Field(default="", max_length=100, description="CIM模型文件路径")
    description: str = Field(default="", description="小区描述")


class CommunityCreate(CommunityBase):
    """创建小区请求"""
    pass


class CommunityUpdate(BaseModel):
    """更新小区请求 (全部可选)"""
    name: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=255)
    build_year: Optional[int] = None
    cim_model_file: Optional[str] = None
    description: Optional[str] = None


class CommunityResponse(BaseModel):
    """小区响应（匹配 DB 列）"""
    id: int
    name: str
    address: str = ""
    build_year: Optional[int] = None
    cim_model_file: str = ""
    description: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================== 改造项目 RenewalProject =====================
# DB 实际列: id, community_id, name, project_type, budget, progress, ai_assessment, start_date, end_date, created_at, updated_at
class RenewalProjectBase(BaseModel):
    """项目基础字段（匹配 DB 列）"""
    community_id: int = Field(..., description="所属小区ID")
    name: str = Field(..., max_length=200, description="项目名称")
    project_type: str = Field(default="", max_length=50, description="项目类型")
    budget: float = Field(default=0.0, description="预算金额")
    progress: str = Field(default="pending", max_length=20, description="项目阶段: pending/in_progress/completed")
    ai_assessment: str = Field(default="", description="AI评估报告")
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class RenewalProjectCreate(RenewalProjectBase):
    """创建项目请求"""
    pass


class RenewalProjectUpdate(BaseModel):
    """更新项目请求（匹配 DB 列）"""
    community_id: Optional[int] = None
    name: Optional[str] = Field(None, max_length=200)
    project_type: Optional[str] = None
    budget: Optional[float] = None
    progress: Optional[str] = Field(None, max_length=20)
    ai_assessment: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class RenewalProjectResponse(BaseModel):
    """项目响应（匹配 DB 列）"""
    id: int
    community_id: int
    name: str
    project_type: str = ""
    budget: Optional[float] = None
    progress: str = "pending"
    ai_assessment: str = ""
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    community_name: Optional[str] = Field(None, description="小区名称 (联查扩展)")

    class Config:
        from_attributes = True


# ===================== 设施 Facility =====================
# DB 实际列: id, community_id, name, facility_type, latitude, longitude, status, cim_id, installation_date, description, created_at, updated_at
class FacilityBase(BaseModel):
    """设施基础字段（匹配 DB 列）"""
    community_id: int = Field(..., description="所属小区ID")
    name: str = Field(..., max_length=100, description="设施名称")
    facility_type: str = Field(default="", max_length=50, description="设施类型")
    latitude: Optional[float] = Field(None, description="纬度")
    longitude: Optional[float] = Field(None, description="经度")
    cim_id: str = Field(default="", max_length=100, description="CIM模型ID")
    installation_date: Optional[date] = None
    description: str = Field(default="", description="设施描述")


class FacilityCreate(FacilityBase):
    """创建设施请求"""
    pass


class FacilityUpdate(BaseModel):
    """更新设施请求（匹配 DB 列）"""
    name: Optional[str] = Field(None, max_length=100)
    facility_type: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: Optional[str] = Field(None, max_length=20)
    cim_id: Optional[str] = None
    installation_date: Optional[date] = None
    description: Optional[str] = None


class FacilityResponse(BaseModel):
    """设施响应（匹配 DB 列）"""
    id: int
    community_id: int
    name: str
    facility_type: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: str = "normal"
    cim_id: str = ""
    installation_date: Optional[date] = None
    description: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True