"""
合同模型
表名：contract
"""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, func, BigInteger, Numeric
)
from sqlalchemy.orm import relationship
from database import Base


class Contract(Base):
    """工程合同模型 (表名：contract)"""
    __tablename__ = "contract"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    contract_no = Column(String(100), unique=True, nullable=False, comment="合同编号")
    name = Column(String(200), nullable=False, comment="合同名称")
    party_a = Column(String(200), nullable=False, comment="甲方（发包方）")
    party_b = Column(String(200), nullable=False, comment="乙方（承包方）")
    amount = Column(Numeric(15, 2), nullable=False, default=0, comment="合同金额")
    sign_date = Column(DateTime, nullable=False, default=func.now(), comment="签订日期")
    start_date = Column(DateTime, nullable=True, comment="开工日期")
    end_date = Column(DateTime, nullable=True, comment="竣工日期")
    status = Column(String(20), nullable=False, default="draft", comment="状态：draft/active/completed/cancelled")
    description = Column(Text, nullable=True, comment="合同描述")
    attachment = Column(String(255), nullable=True, comment="附件路径")
    project_id = Column(BigInteger, ForeignKey("renewal_project.id", ondelete="SET NULL"), nullable=True, comment="关联项目 ID")
    created_at = Column(DateTime, nullable=False, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, nullable=True, onupdate=func.now(), comment="更新时间")
    created_by_id = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True, comment="创建人 ID")

    project = relationship("RenewalProject", foreign_keys=[project_id])

    def __repr__(self):
        return f"<Contract {self.contract_no}>"