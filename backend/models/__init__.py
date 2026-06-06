"""
模型包 - 统一导出所有 SQLAlchemy ORM 模型
迁移自 wgx/backend/models.py 和 wgx/community_app/models.py
"""
from .user import AdminUser, RegularUser
from .community import Community, RenewalProject, Facility, ProjectVote
from .feedback import UserFeedback
from .management import (
    ProjectProgress,
    FundRecord,
    ComplianceCheck,
    DataReport,
    ApprovalRequest,
    HiddenDangerScan,
)
from .design import DesignPlan, DesignDrawing
from .contract import Contract

__all__ = [
    "AdminUser",
    "RegularUser",
    "Community",
    "RenewalProject",
    "Facility",
    "UserFeedback",
    "ProjectVote",
    "ProjectProgress",
    "FundRecord",
    "ComplianceCheck",
    "DataReport",
    "ApprovalRequest",
    "HiddenDangerScan",
    "DesignPlan",
    "DesignDrawing",
    "Contract",
]
