"""
管理类模型
100% 匹配 MySQL 数据库实际列名 (project_progress, fund_record, compliance_check,
data_report, approval_request, hidden_danger_scan)
"""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Float, Boolean, Date,
    ForeignKey, func, BigInteger, Numeric, JSON
)
from sqlalchemy.orm import relationship
from database import Base


class ProjectProgress(Base):
    """项目进度记录模型 (表名: project_progress)"""
    __tablename__ = "project_progress"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("renewal_project.id", ondelete="CASCADE"), nullable=False)
    progress_stage = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    completion_percentage = Column(Integer, nullable=False, default=0)
    images = Column(String(100), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    recorded_by_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)

    project = relationship("RenewalProject", back_populates="progress_records")

    def __repr__(self):
        return f"<ProjectProgress {self.progress_stage}>"


class FundRecord(Base):
    """资金记录模型 (表名: fund_record)"""
    __tablename__ = "fund_record"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("renewal_project.id", ondelete="CASCADE"), nullable=False)
    fund_type = Column(String(50), nullable=False)
    expense_type = Column(String(50), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False, default=0)
    description = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    approval_comment = Column(Text, nullable=False, default="")
    created_at = Column(DateTime, nullable=False, default=func.now())
    approved_at = Column(DateTime, nullable=True)
    applicant_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)
    approver_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)

    project = relationship("RenewalProject", foreign_keys=[project_id])

    def __repr__(self):
        return f"<FundRecord {self.amount}>"


class ComplianceCheck(Base):
    """合规检查记录模型 (表名: compliance_check)"""
    __tablename__ = "compliance_check"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("renewal_project.id", ondelete="CASCADE"), nullable=False)
    check_type = Column(String(50), nullable=False)
    check_item = Column(String(200), nullable=False)
    result = Column(String(20), nullable=False, default="pending")
    description = Column(Text, nullable=False)
    issues = Column(Text, nullable=False)
    suggestions = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    checked_by_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)

    project = relationship("RenewalProject", foreign_keys=[project_id])

    def __repr__(self):
        return f"<ComplianceCheck {self.check_item}>"


class DataReport(Base):
    """数据报告模型 (表名: data_report)"""
    __tablename__ = "data_report"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    community_id = Column(BigInteger, ForeignKey("community.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    report_type = Column(String(50), nullable=False)
    content = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="draft")
    attachment = Column(String(100), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    submitted_at = Column(DateTime, nullable=True)
    reporter_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)

    def __repr__(self):
        return f"<DataReport {self.title}>"


class ApprovalRequest(Base):
    """审批请求模型 (表名: approval_request)"""
    __tablename__ = "approval_request"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("renewal_project.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    request_type = Column(String(50), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    approval_comment = Column(Text, nullable=False, default="")
    attachment = Column(String(100), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    approved_at = Column(DateTime, nullable=True)
    applicant_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)
    approver_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)

    project = relationship("RenewalProject", foreign_keys=[project_id])

    def __repr__(self):
        return f"<ApprovalRequest {self.title}>"


class HiddenDangerScan(Base):
    """隐患扫描记录模型 (表名: hidden_danger_scan)"""
    __tablename__ = "hidden_danger_scan"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    community_id = Column(BigInteger, ForeignKey("community.id", ondelete="CASCADE"), nullable=False)
    scan_time = Column(DateTime, nullable=False, default=func.now())
    danger_list = Column(JSON, nullable=False, default=list)
    risk_level = Column(String(20), nullable=False, default="low")
    dangers_found = Column(Integer, nullable=False, default=0)
    overall_risk = Column(String(50), nullable=False, default="")
    analysis_summary = Column(Text, nullable=False, default="")
    priority_actions = Column(JSON, nullable=False, default=list)
    model_file = Column(String(255), nullable=False, default="")
    facilities_scanned = Column(Integer, nullable=False, default=0)
    scanned_by_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)

    community = relationship("Community", backref="danger_scans", foreign_keys=[community_id])

    def __repr__(self):
        return f"<HiddenDangerScan risk={self.risk_level}>"