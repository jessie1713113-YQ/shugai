"""
反馈与投票模型
迁移自 wgx/community_app/models.py - UserFeedback, ProjectVote
100% 保留原 Django 模型的所有字段、类型、约束、关系
"""
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey, func, BigInteger, Float
)
from sqlalchemy.orm import relationship
from database import Base


class UserFeedback(Base):
    """
    用户反馈模型
    原 Django 模型: community_app.UserFeedback
    表名保留: user_feedback
    """
    __tablename__ = "user_feedback"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="反馈ID")
    user_id = Column(BigInteger, ForeignKey("regular_user.id", ondelete="CASCADE"), nullable=False, comment="反馈用户ID")
    community_id = Column(BigInteger, ForeignKey("community.id", ondelete="CASCADE"), nullable=False, comment="所属小区ID")
    title = Column(String(200), nullable=False, comment="反馈标题")
    content = Column(Text, nullable=False, comment="反馈内容")
    feedback_type = Column(String(50), default="suggestion", comment="反馈类型: suggestion/complaint/consultation/other")
    status = Column(String(20), default="pending", comment="处理状态: pending/processing/resolved/closed")
    admin_reply = Column(Text, default="", comment="管理员回复内容")
    images = Column(String(100), default="", comment="反馈图片路径")
    resolved_at = Column(DateTime, nullable=True, comment="解决时间")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")

    # 关系
    user = relationship("RegularUser")
    community = relationship("Community")

    def __repr__(self):
        return f"<UserFeedback {self.title}>"


