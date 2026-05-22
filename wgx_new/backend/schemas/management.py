"""
管理类 Pydantic Schemas
严格匹配 MySQL 数据库实际列名
"""
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


# ===================== 项目进度 ProjectProgress =====================
# DB 实际列: id, project_id, progress_stage, description, completion_percentage, images, created_at, recorded_by_id
class ProgressBase(BaseModel):
    """进度基础字段（匹配 DB 列）"""
    project_id: int = Field(..., description="所属项目ID")
    progress_stage: str = Field(..., max_length=100, description="进度阶段名称")
    description: str = Field(default="", description="进度描述")
    completion_percentage: int = Field(default=0, ge=0, le=100, description="完成百分比")
    images: str = Field(default="", description="图片路径，逗号分隔")


class ProgressCreate(ProgressBase):
    """创建进度请求"""
    pass


class ProgressResponse(BaseModel):
    """进度响应（匹配 DB 列）"""
    id: int
    project_id: int
    progress_stage: str
    description: str = ""
    completion_percentage: int = 0
    images: str = ""
    recorded_by_id: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================== 资金记录 FundRecord =====================
# DB 实际列: id, project_id, fund_type, expense_type, amount, description, status, approval_comment, created_at, approved_at, applicant_id, approver_id
class FundRecordBase(BaseModel):
    """资金记录基础字段（匹配 DB 列）"""
    project_id: int = Field(..., description="所属项目ID")
    fund_type: str = Field(default="income", description="资金类型: income/expense")
    expense_type: str = Field(default="", max_length=50, description="支出分类")
    amount: float = Field(default=0.0, description="金额")
    description: str = Field(default="", description="描述")


class FundRecordCreate(FundRecordBase):
    """创建资金记录请求"""
    pass


class FundRecordUpdate(BaseModel):
    """更新资金记录请求（匹配 DB 列）"""
    fund_type: Optional[str] = None
    expense_type: Optional[str] = None
    amount: Optional[float] = None
    description: Optional[str] = None
    status: Optional[str] = None


class FundRecordApprove(BaseModel):
    """资金审批请求"""
    status: str = Field(..., description="审批结果: approved/rejected")
    approval_comment: str = Field(default="", description="审批意见")


class FundRecordResponse(BaseModel):
    """资金记录响应（匹配 DB 列）"""
    id: int
    project_id: int
    fund_type: str
    expense_type: str = ""
    amount: float = 0.0
    description: str = ""
    status: str = "pending"
    approval_comment: str = ""
    applicant_id: Optional[int] = None
    approver_id: Optional[int] = None
    approved_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================== 合规检查 ComplianceCheck =====================
# DB 实际列: id, project_id, check_type, check_item, result, description, issues, suggestions, created_at, checked_by_id
class ComplianceCheckBase(BaseModel):
    """检查基础字段（匹配 DB 列）"""
    project_id: int = Field(..., description="所属项目ID")
    check_type: str = Field(default="", max_length=50, description="检查类型")
    check_item: str = Field(..., max_length=200, description="检查项名称")
    description: str = Field(default="", description="描述")


class ComplianceCheckCreate(ComplianceCheckBase):
    """创建检查请求"""
    pass


class ComplianceCheckUpdate(BaseModel):
    """更新检查请求（匹配 DB 列）"""
    check_type: Optional[str] = None
    check_item: Optional[str] = None
    description: Optional[str] = None
    result: Optional[str] = None
    issues: Optional[str] = None
    suggestions: Optional[str] = None


class ComplianceCheckResponse(BaseModel):
    """检查响应（匹配 DB 列）"""
    id: int
    project_id: int
    check_type: str = ""
    check_item: str = ""
    result: str = "pending"
    description: str = ""
    issues: str = ""
    suggestions: str = ""
    checked_by_id: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================== 数据上报 DataReport =====================
# DB 实际列: id, community_id, title, report_type, content, status, attachment, created_at, submitted_at, reporter_id
class DataReportBase(BaseModel):
    """上报基础字段（匹配 DB 列）"""
    community_id: int = Field(..., description="所属小区ID")
    report_type: str = Field(default="", max_length=50, description="上报类型")
    title: str = Field(..., max_length=200, description="上报标题")
    content: str = Field(default="", description="上报内容")


class DataReportCreate(DataReportBase):
    """创建上报请求"""
    pass


class DataReportUpdate(BaseModel):
    """更新上报请求（匹配 DB 列）"""
    report_type: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None


class DataReportApprove(BaseModel):
    """上报审批请求"""
    status: str = Field(..., description="审批结果: approved/rejected")


class DataReportResponse(BaseModel):
    """上报响应（匹配 DB 列）"""
    id: int
    community_id: int
    title: str
    report_type: str = ""
    content: str = ""
    status: str = "draft"
    attachment: str = ""
    reporter_id: Optional[int] = None
    submitted_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================== 审批请求 ApprovalRequest =====================
# DB 实际列: id, project_id, title, request_type, description, status, approval_comment, attachment, created_at, approved_at, applicant_id, approver_id
class ApprovalRequestBase(BaseModel):
    """审批基础字段（匹配 DB 列）"""
    project_id: Optional[int] = Field(None, description="所属项目ID")
    title: str = Field(..., max_length=200, description="审批标题")
    request_type: str = Field(default="", max_length=50, description="审批类型")
    description: str = Field(default="", description="审批描述")
    attachment: str = Field(default="", description="附件路径")


class ApprovalRequestCreate(ApprovalRequestBase):
    """创建审批请求"""
    pass


class ApprovalRequestApprove(BaseModel):
    """审批处理请求"""
    status: str = Field(..., description="审批结果: approved/rejected")
    approval_comment: str = Field(default="", description="审批意见")


class ApprovalRequestResponse(BaseModel):
    """审批响应（匹配 DB 列）"""
    id: int
    project_id: Optional[int] = None
    title: str
    request_type: str = ""
    description: str = ""
    status: str = "pending"
    approval_comment: str = ""
    attachment: str = ""
    applicant_id: Optional[int] = None
    approver_id: Optional[int] = None
    approved_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ===================== 隐患扫描 HiddenDangerScan =====================
# DB 实际列: id, community_id, scan_time, danger_list, risk_level, dangers_found, overall_risk, analysis_summary, priority_actions, model_file, facilities_scanned, scanned_by_id
class HiddenDangerScanBase(BaseModel):
    """隐患基础字段（匹配 DB 列）"""
    community_id: int = Field(..., description="所属小区ID")


class HiddenDangerScanCreate(HiddenDangerScanBase):
    """创建隐患扫描请求"""
    pass


class HiddenDangerScanUpdate(BaseModel):
    """更新隐患请求（匹配 DB 列）"""
    risk_level: Optional[str] = None
    overall_risk: Optional[str] = None
    analysis_summary: Optional[str] = None


class HiddenDangerScanResolve(BaseModel):
    """隐患处理请求"""
    risk_level: str = Field(default="resolved", description="处理后的风险等级")


class HiddenDangerScanResponse(BaseModel):
    """隐患响应（匹配 DB 列）"""
    id: int
    community_id: int
    scan_time: Optional[datetime] = None
    danger_list: Any = Field(default=[], description="隐患列表 JSON")
    risk_level: str = "low"
    dangers_found: int = 0
    overall_risk: str = ""
    analysis_summary: str = ""
    priority_actions: Any = Field(default=[], description="优先行动 JSON")
    model_file: str = ""
    facilities_scanned: int = 0
    scanned_by_id: Optional[int] = None

    class Config:
        from_attributes = True