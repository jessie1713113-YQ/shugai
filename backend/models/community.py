"""
社区核心业务模型
100% 匹配 MySQL 数据库实际列名 (community, renewal_project, facility)
"""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Float, Boolean, Date,
    ForeignKey, func, BigInteger, Numeric, JSON
)
from sqlalchemy.orm import relationship
from database import Base


class Community(Base):
    """小区模型 (表名: community)"""
    __tablename__ = "community"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    address = Column(String(255), nullable=False)
    build_year = Column(Integer, nullable=True)
    cim_model_file = Column(String(100), nullable=True)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now())

    projects = relationship("RenewalProject", back_populates="community", cascade="all, delete-orphan")
    facilities = relationship("Facility", back_populates="community", cascade="all, delete-orphan")
    design_plans = relationship("DesignPlan", back_populates="community", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Community {self.name}>"


class RenewalProject(Base):
    """改造项目模型 (表名: renewal_project)"""
    __tablename__ = "renewal_project"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    community_id = Column(BigInteger, ForeignKey("community.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    project_type = Column(String(50), nullable=False)
    budget = Column(Numeric(12, 2), nullable=True)
    progress = Column(String(20), nullable=False, default="pending")
    ai_assessment = Column(Text, nullable=False, default="")
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now())

    community = relationship("Community", back_populates="projects")
    progress_records = relationship("ProjectProgress", back_populates="project", cascade="all, delete-orphan")
    votes = relationship("ProjectVote", back_populates="project", cascade="all, delete-orphan")
    design_drawings = relationship("DesignDrawing", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<RenewalProject {self.name}>"


class Facility(Base):
    """公共设施模型 (表名: facility)"""
    __tablename__ = "facility"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    community_id = Column(BigInteger, ForeignKey("community.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    facility_type = Column(String(50), nullable=False)
    latitude = Column(Numeric(9, 6), nullable=True)
    longitude = Column(Numeric(9, 6), nullable=True)
    status = Column(String(20), nullable=False, default="normal")
    cim_id = Column(String(100), nullable=False, default="")
    installation_date = Column(Date, nullable=True)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, nullable=False, default=func.now())

    community = relationship("Community", back_populates="facilities")

    def __repr__(self):
        return f"<Facility {self.name}>"


class ProjectVote(Base):
    """项目投票模型 (表名: project_vote)"""
    __tablename__ = "project_vote"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_id = Column(BigInteger, ForeignKey("renewal_project.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("regular_user.id", ondelete="CASCADE"), nullable=False)
    vote_option = Column(String(50), nullable=False)
    comment = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now())

    project = relationship("RenewalProject", back_populates="votes")
    user = relationship("RegularUser", foreign_keys=[user_id])

    def __repr__(self):
        return f"<ProjectVote {self.vote_option}>"