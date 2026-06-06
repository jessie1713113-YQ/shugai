"""
社区管理 API 路由
严格匹配 MySQL 数据库实际列名
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime

from database import get_db
from models import Community, Facility, RenewalProject
from schemas.community import (
    CommunityCreate, CommunityUpdate, CommunityResponse,
    FacilityCreate, FacilityUpdate, FacilityResponse,
)
from auth import require_admin, require_superuser
from utils import paginate, success_response, update_model_instance

router = APIRouter(prefix="/api/community", tags=["社区管理"])


# ===================== 小区管理 Community =====================
# DB 实际列: id, name, address, build_year, cim_model_file, description, created_at, updated_at
@router.get("/list")
def community_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    keyword: Optional[str] = Query(default=None, description="搜索关键词"),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(Community)

    if keyword:
        query = query.filter(
            Community.name.contains(keyword) |
            Community.address.contains(keyword)
        )

    total = query.count()
    offset = (page - 1) * page_size
    communities = query.order_by(desc(Community.created_at)).offset(offset).limit(page_size).all()

    items = [
        CommunityResponse(
            id=c.id, name=c.name, address=c.address or "",
            build_year=c.build_year, cim_model_file=c.cim_model_file or "",
            description=c.description or "",
            created_at=c.created_at, updated_at=c.updated_at,
        ).model_dump()
        for c in communities
    ]
    return paginate(items, total, page, page_size)


@router.get("/all")
def community_all(
    keyword: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(Community)
    if keyword:
        query = query.filter(Community.name.contains(keyword))

    communities = query.order_by(desc(Community.created_at)).all()
    items = [{"id": c.id, "name": c.name} for c in communities]
    return {"success": True, "data": items}


@router.get("/detail/{community_id}")
def community_detail(
    community_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    c = db.query(Community).filter(Community.id == community_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="小区不存在")

    return {
        "success": True,
        "data": CommunityResponse(
            id=c.id, name=c.name, address=c.address or "",
            build_year=c.build_year, cim_model_file=c.cim_model_file or "",
            description=c.description or "",
            created_at=c.created_at, updated_at=c.updated_at,
        ).model_dump(),
    }


@router.post("/create")
def community_create(
    request: CommunityCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    existing = db.query(Community).filter(Community.name == request.name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="小区名称已存在")

    community = Community(
        name=request.name,
        address=request.address,
        build_year=request.build_year,
        cim_model_file=request.cim_model_file,
        description=request.description,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    db.add(community)
    db.commit()
    db.refresh(community)
    return success_response("小区创建成功", {"id": community.id})


@router.put("/update/{community_id}")
def community_update(
    community_id: int,
    request: CommunityUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    c = db.query(Community).filter(Community.id == community_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="小区不存在")

    update_data = request.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now()
    update_model_instance(c, update_data)
    db.commit()
    return success_response("小区更新成功")


@router.delete("/delete/{community_id}")
def community_delete(
    community_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_superuser),
):
    c = db.query(Community).filter(Community.id == community_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="小区不存在")

    db.delete(c)
    db.commit()
    return success_response("小区已删除")


# ===================== 设施管理 Facility =====================
# DB 实际列: id, community_id, name, facility_type, latitude, longitude, status, cim_id, installation_date, description, created_at, updated_at
@router.get("/facility/list")
def facility_list(
    community_id: int = Query(..., description="小区ID"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(Facility).filter(Facility.community_id == community_id)
    total = query.count()
    offset = (page - 1) * page_size
    facilities = query.order_by(desc(Facility.created_at)).offset(offset).limit(page_size).all()

    items = [
        FacilityResponse(
            id=f.id, community_id=f.community_id, name=f.name,
            facility_type=f.facility_type or "",
            latitude=f.latitude, longitude=f.longitude,
            status=f.status or "normal", cim_id=f.cim_id or "",
            installation_date=f.installation_date,
            description=f.description or "",
            created_at=f.created_at, updated_at=f.updated_at,
        ).model_dump()
        for f in facilities
    ]
    return paginate(items, total, page, page_size)


@router.post("/facility/create")
def facility_create(
    request: FacilityCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    facility = Facility(
        community_id=request.community_id,
        name=request.name,
        facility_type=request.facility_type,
        latitude=request.latitude,
        longitude=request.longitude,
        cim_id=request.cim_id,
        installation_date=request.installation_date,
        description=request.description,
        status="normal",
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    db.add(facility)
    db.commit()
    db.refresh(facility)
    return success_response("设施创建成功", {"id": facility.id})


@router.put("/facility/update/{facility_id}")
def facility_update(
    facility_id: int,
    request: FacilityUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    f = db.query(Facility).filter(Facility.id == facility_id).first()
    if not f:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设施不存在")

    update_data = request.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now()
    update_model_instance(f, update_data)
    db.commit()
    return success_response("设施更新成功")


@router.delete("/facility/delete/{facility_id}")
def facility_delete(
    facility_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    f = db.query(Facility).filter(Facility.id == facility_id).first()
    if not f:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="设施不存在")

    db.delete(f)
    db.commit()
    return success_response("设施已删除")


# ===================== AI 功能 =====================
@router.post("/{community_id}/ai-renovation-plan")
def ai_renovation_plan(
    community_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    community = db.query(Community).filter(Community.id == community_id).first()
    if not community:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="小区不存在")

    projects = db.query(RenewalProject).filter(
        RenewalProject.community_id == community_id
    ).all()

    project_count = len(projects)
    completed = sum(1 for p in projects if p.progress == "completed")
    in_progress = sum(1 for p in projects if p.progress == "in_progress")

    plan = {
        "community_id": community_id,
        "community_name": community.name,
        "overview": {
            "total_projects": project_count,
            "completed": completed,
            "in_progress": in_progress,
        },
        "suggested_priorities": {
            "safety": "优先排查老旧管线与消防隐患",
            "infrastructure": "道路修缮、电梯更换按需排期",
            "facility_upgrade": "健身器材/儿童设施可分批推进",
        },
        "estimated_timeline": {
            "phase1": "安全排查与隐患整改 — 1-2个月",
            "phase2": "基础设施升级 — 2-4个月",
            "phase3": "社区环境优化 — 1-3个月",
        },
        "notes": "此为 AI 自动生成的参考方案，请结合实地勘察制定最终计划",
    }
    return success_response("AI改造计划生成成功", plan)


@router.post("/{community_id}/ai-report")
def ai_community_report(
    community_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    community = db.query(Community).filter(Community.id == community_id).first()
    if not community:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="小区不存在")

    projects = db.query(RenewalProject).filter(
        RenewalProject.community_id == community_id
    ).all()

    facilities = db.query(Facility).filter(
        Facility.community_id == community_id
    ).all()

    report = {
        "community_id": community_id,
        "community_name": community.name,
        "basic_info": {
            "address": community.address or "未登记",
            "build_year": community.build_year,
            "description": community.description or "",
        },
        "project_summary": {
            "total": len(projects),
            "completed": sum(1 for p in projects if p.progress == "completed"),
            "in_progress": sum(1 for p in projects if p.progress == "in_progress"),
            "pending": sum(1 for p in projects if p.progress == "pending"),
        },
        "facility_summary": {
            "total": len(facilities),
            "normal": sum(1 for f in facilities if f.status == "normal"),
            "maintenance": sum(1 for f in facilities if f.status == "maintenance"),
        },
        "generated_at": str(datetime.now()),
        "note": "本报告由 AI 自动生成，数据来源于系统记录，仅供参考",
    }
    return success_response("AI综合报告生成成功", report)