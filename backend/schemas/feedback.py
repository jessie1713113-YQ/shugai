"""
反馈与投票 Pydantic Schemas
严格匹配 MySQL 数据库实际列名
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ===================== 用户反馈 UserFeedback =====================
# DB 实际列: id, user_id, community_id, title, content, feedback_type, status, admin_reply, images, resolved_at, created_at, updated_at
class FeedbackBase(BaseModel):
    """反馈基础字段（匹配 DB 列）"""
    community_id: int = Field(..., description="所属小区ID")
    title: str = Field(..., max_length=200, description="反馈标题")
    content: str = Field(..., description="反馈内容")
    feedback_type: str = Field(default="suggestion", description="反馈类型: suggestion/complaint/consultation/other")


class FeedbackCreate(FeedbackBase):
    """创建反馈请求"""
    pass


class FeedbackUpdate(BaseModel):
    """更新反馈请求（匹配 DB 列）"""
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    feedback_type: Optional[str] = None
    status: Optional[str] = None


class FeedbackReplyRequest(BaseModel):
    """反馈回复请求"""
    admin_reply: str = Field(..., description="回复内容")
    status: str = Field(default="resolved", description="同时设置状态为 resolved")


class FeedbackResponse(BaseModel):
    """反馈响应（匹配 DB 列）"""
    id: int
    user_id: int
    community_id: int
    title: str
    content: str
    feedback_type: str
    status: str
    admin_reply: str = ""
    images: str = ""
    resolved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    username: Optional[str] = Field(None, description="反馈用户名 (联查扩展)")

    class Config:
        from_attributes = True


# ===================== 项目投票 ProjectVote =====================
# DB 实际列: id, project_id, user_id, vote_option, comment, created_at
class VoteBase(BaseModel):
    """投票基础字段（匹配 DB 列：vote_option 非 vote_type！）"""
    project_id: int = Field(..., description="关联项目ID")
    vote_option: str = Field(default="support", description="投票选项: support/oppose/abstain")
    comment: str = Field(default="", description="投票备注")


class VoteCreate(VoteBase):
    """创建投票请求"""
    pass


class VoteResponse(BaseModel):
    """投票响应（匹配 DB 列）"""
    id: int
    user_id: int
    project_id: int
    vote_option: str
    comment: str = ""
    created_at: Optional[datetime] = None
    username: Optional[str] = Field(None, description="投票用户名 (联查扩展)")

    class Config:
        from_attributes = True


class VoteStats(BaseModel):
    """投票统计"""
    project_id: int
    support_count: int = 0
    oppose_count: int = 0
    abstain_count: int = 0
    total_count: int = 0