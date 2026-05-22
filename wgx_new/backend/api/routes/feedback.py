"""
反馈与投票 API 路由
严格匹配 MySQL 数据库实际列名 (vote_option 非 vote_type)
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime

from database import get_db
from models import UserFeedback, ProjectVote, RegularUser
from schemas.feedback import (
    FeedbackCreate, FeedbackUpdate, FeedbackReplyRequest, FeedbackResponse,
    VoteCreate, VoteResponse, VoteStats,
)
from auth import require_admin, require_regular_user
from utils import paginate, success_response, update_model_instance

router = APIRouter(prefix="/api/feedback", tags=["反馈投票"])


# ===================== 用户反馈 =====================
@router.get("/list")
def feedback_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    community_id: Optional[int] = Query(default=None),
    feedback_type: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    keyword: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(UserFeedback)

    if community_id:
        query = query.filter(UserFeedback.community_id == community_id)
    if feedback_type:
        query = query.filter(UserFeedback.feedback_type == feedback_type)
    if status:
        query = query.filter(UserFeedback.status == status)
    if keyword:
        query = query.filter(
            UserFeedback.title.contains(keyword) |
            UserFeedback.content.contains(keyword)
        )

    total = query.count()
    offset = (page - 1) * page_size
    feedbacks = query.order_by(desc(UserFeedback.created_at)).offset(offset).limit(page_size).all()

    items = []
    for f in feedbacks:
        user = db.query(RegularUser).filter(RegularUser.id == f.user_id).first() if f.user_id else None
        items.append(FeedbackResponse(
            id=f.id, user_id=f.user_id, community_id=f.community_id,
            title=f.title, content=f.content, feedback_type=f.feedback_type or "suggestion",
            status=f.status or "pending", admin_reply=f.admin_reply or "",
            images=f.images or "", resolved_at=f.resolved_at,
            created_at=f.created_at, updated_at=f.updated_at,
            username=user.username if user else None,
        ).model_dump())
    return paginate(items, total, page, page_size)


@router.get("/my")
def my_feedback(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_regular_user),
):
    user_id = user_info["user"].id
    query = db.query(UserFeedback).filter(UserFeedback.user_id == user_id)
    if status:
        query = query.filter(UserFeedback.status == status)

    total = query.count()
    offset = (page - 1) * page_size
    feedbacks = query.order_by(desc(UserFeedback.created_at)).offset(offset).limit(page_size).all()

    items = [
        FeedbackResponse(
            id=f.id, user_id=f.user_id, community_id=f.community_id,
            title=f.title, content=f.content, feedback_type=f.feedback_type or "suggestion",
            status=f.status or "pending", admin_reply=f.admin_reply or "",
            images=f.images or "", resolved_at=f.resolved_at,
            created_at=f.created_at, updated_at=f.updated_at,
            username=user_info["user"].username,
        ).model_dump()
        for f in feedbacks
    ]
    return paginate(items, total, page, page_size)


@router.get("/detail/{feedback_id}")
def feedback_detail(
    feedback_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    f = db.query(UserFeedback).filter(UserFeedback.id == feedback_id).first()
    if not f:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="反馈不存在")

    user = db.query(RegularUser).filter(RegularUser.id == f.user_id).first() if f.user_id else None
    return {
        "success": True,
        "data": FeedbackResponse(
            id=f.id, user_id=f.user_id, community_id=f.community_id,
            title=f.title, content=f.content, feedback_type=f.feedback_type or "suggestion",
            status=f.status or "pending", admin_reply=f.admin_reply or "",
            images=f.images or "", resolved_at=f.resolved_at,
            created_at=f.created_at, updated_at=f.updated_at,
            username=user.username if user else None,
        ).model_dump(),
    }


@router.post("/create")
def feedback_create(
    request: FeedbackCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_regular_user),
):
    feedback = UserFeedback(
        user_id=user_info["user"].id,
        community_id=request.community_id,
        title=request.title,
        content=request.content,
        feedback_type=request.feedback_type,
        status="pending",
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return success_response("反馈提交成功", {"id": feedback.id})


@router.put("/update/{feedback_id}")
def feedback_update(
    feedback_id: int,
    request: FeedbackUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    f = db.query(UserFeedback).filter(UserFeedback.id == feedback_id).first()
    if not f:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="反馈不存在")
    update_model_instance(f, request.model_dump(exclude_unset=True))
    f.updated_at = datetime.now()
    db.commit()
    return success_response("反馈更新成功")


@router.post("/reply/{feedback_id}")
def feedback_reply(
    feedback_id: int,
    request: FeedbackReplyRequest,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    f = db.query(UserFeedback).filter(UserFeedback.id == feedback_id).first()
    if not f:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="反馈不存在")

    f.admin_reply = request.admin_reply
    f.status = "resolved"
    f.resolved_at = datetime.now()
    f.updated_at = datetime.now()
    db.commit()
    return success_response("回复成功")


@router.delete("/delete/{feedback_id}")
def feedback_delete(
    feedback_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    f = db.query(UserFeedback).filter(UserFeedback.id == feedback_id).first()
    if not f:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="反馈不存在")
    db.delete(f)
    db.commit()
    return success_response("反馈已删除")


# ===================== 项目投票 =====================
# 注意: DB 列名是 vote_option，非 vote_type！
@router.get("/vote/list")
def vote_list(
    project_id: int = Query(..., description="项目ID"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(ProjectVote).filter(ProjectVote.project_id == project_id)
    total = query.count()
    offset = (page - 1) * page_size
    votes = query.order_by(desc(ProjectVote.created_at)).offset(offset).limit(page_size).all()

    items = []
    for v in votes:
        user = db.query(RegularUser).filter(RegularUser.id == v.user_id).first() if v.user_id else None
        items.append(VoteResponse(
            id=v.id, user_id=v.user_id, project_id=v.project_id,
            vote_option=v.vote_option or "support", comment=v.comment or "",
            created_at=v.created_at,
            username=user.username if user else None,
        ).model_dump())
    return paginate(items, total, page, page_size)


@router.get("/vote/stats/{project_id}")
def vote_stats(
    project_id: int,
    db: Session = Depends(get_db),
):
    support_count = db.query(ProjectVote).filter(
        ProjectVote.project_id == project_id, ProjectVote.vote_option == "support"
    ).count()
    oppose_count = db.query(ProjectVote).filter(
        ProjectVote.project_id == project_id, ProjectVote.vote_option == "oppose"
    ).count()
    abstain_count = db.query(ProjectVote).filter(
        ProjectVote.project_id == project_id, ProjectVote.vote_option == "abstain"
    ).count()

    return {
        "success": True,
        "data": VoteStats(
            project_id=project_id,
            support_count=support_count,
            oppose_count=oppose_count,
            abstain_count=abstain_count,
            total_count=support_count + oppose_count + abstain_count,
        ).model_dump(),
    }


@router.post("/vote/create")
def vote_create(
    request: VoteCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_regular_user),
):
    user_id = user_info["user"].id

    existing = db.query(ProjectVote).filter(
        ProjectVote.project_id == request.project_id,
        ProjectVote.user_id == user_id,
    ).first()

    if existing:
        existing.vote_option = request.vote_option
        existing.comment = request.comment
        db.commit()
        return success_response("投票已更新")

    vote = ProjectVote(
        user_id=user_id,
        project_id=request.project_id,
        vote_option=request.vote_option,
        comment=request.comment,
        created_at=datetime.now(),
    )
    db.add(vote)
    db.commit()
    db.refresh(vote)
    return success_response("投票成功")


@router.get("/vote/my")
def my_vote(
    project_id: int = Query(..., description="项目ID"),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_regular_user),
):
    vote = db.query(ProjectVote).filter(
        ProjectVote.project_id == project_id,
        ProjectVote.user_id == user_info["user"].id,
    ).first()

    if not vote:
        return {"success": True, "data": None}

    return {
        "success": True,
        "data": VoteResponse(
            id=vote.id, user_id=vote.user_id, project_id=vote.project_id,
            vote_option=vote.vote_option or "support", comment=vote.comment or "",
            created_at=vote.created_at, username=user_info["user"].username,
        ).model_dump(),
    }