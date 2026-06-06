"""
合同 Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date


# ===================== 合同 Contract =====================
class ContractBase(BaseModel):
    """合同基础字段"""
    contract_no: str = Field(..., max_length=100, description="合同编号")
    name: str = Field(..., max_length=200, description="合同名称")
    party_a: str = Field(..., max_length=200, description="甲方（发包方）")
    party_b: str = Field(..., max_length=200, description="乙方（承包方）")
    amount: float = Field(default=0.0, description="合同金额")
    sign_date: Optional[date] = Field(default=None, description="签订日期")
    start_date: Optional[date] = Field(default=None, description="开工日期")
    end_date: Optional[date] = Field(default=None, description="竣工日期")
    status: str = Field(default="draft", description="状态：draft/active/completed/cancelled")
    description: Optional[str] = Field(default="", description="合同描述")
    attachment: Optional[str] = Field(default="", description="附件路径")
    project_id: Optional[int] = Field(default=None, description="关联项目 ID")


class ContractCreate(ContractBase):
    """创建合同请求"""
    pass


class ContractUpdate(BaseModel):
    """更新合同请求"""
    contract_no: Optional[str] = None
    name: Optional[str] = None
    party_a: Optional[str] = None
    party_b: Optional[str] = None
    amount: Optional[float] = None
    sign_date: Optional[date] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[str] = None
    description: Optional[str] = None
    attachment: Optional[str] = None
    project_id: Optional[int] = None


class ContractResponse(BaseModel):
    """合同响应"""
    id: int
    contract_no: str
    name: str
    party_a: str
    party_b: str
    amount: float = 0.0
    sign_date: Optional[date] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: str = "draft"
    description: str = ""
    attachment: str = ""
    project_id: Optional[int] = None
    created_by_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
