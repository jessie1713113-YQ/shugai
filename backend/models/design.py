"""
设计模块模型
包含规划方案 (design_plan) 和设计图纸 (design_drawing) 两个模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func, BigInteger
from sqlalchemy.orm import relationship
from database import Base


class DesignPlan(Base):
    """规划方案模型 (表名：design_plan)"""
    __tablename__ = "design_plan"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    community_id = Column(BigInteger, ForeignKey("community.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    content = Column(Text, nullable=True)
    image = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="draft")  # draft/审批中/已通过/已驳回
    created_by = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=True, onupdate=func.now())

    community = relationship("Community", back_populates="design_plans")

    def __repr__(self):
        return f"<DesignPlan {self.title}>"


class DesignDrawing(Base):
    """设计图纸模型 (表名：design_drawing)"""
    __tablename__ = "design_drawing"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("renewal_project.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    drawing_type = Column(String(50), nullable=False)  # 平面图/立面图/剖面图/效果图/其他
    file_path = Column(String(255), nullable=False)
    version = Column(String(20), nullable=False, default="V1.0")
    upload_date = Column(DateTime, nullable=False, default=func.now())
    uploaded_by = Column(BigInteger, ForeignKey("admin_user.id", ondelete="SET NULL"), nullable=True)

    project = relationship("RenewalProject", back_populates="design_drawings")

    def __repr__(self):
        return f"<DesignDrawing {self.name}>"