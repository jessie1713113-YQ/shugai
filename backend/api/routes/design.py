"""
设计模块 API 路由
包含规划方案和设计图纸的 CRUD 操作
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File, Form
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import desc
from datetime import datetime
from pathlib import Path
import uuid

from database import get_db
from models import DesignPlan, DesignDrawing, Community, RenewalProject
from schemas.design import (
    DesignPlanCreate, DesignPlanUpdate, DesignPlanResponse,
    DesignDrawingCreate, DesignDrawingUpdate, DesignDrawingResponse,
)
from auth import require_admin, get_current_admin_id
from utils import paginate, success_response, update_model_instance
from config import settings

router = APIRouter(prefix="/api/design", tags=["方案设计"])


# ==================== 规划方案 CRUD ====================

@router.get("/plan/list")
def plan_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    community_id: Optional[int] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    keyword: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取规划方案列表"""
    query = db.query(DesignPlan)
    
    if community_id:
        query = query.filter(DesignPlan.community_id == community_id)
    if status_filter:
        query = query.filter(DesignPlan.status == status_filter)
    if keyword:
        query = query.filter(DesignPlan.title.contains(keyword))
    
    total = query.count()
    offset = (page - 1) * page_size
    plans = query.options(selectinload(DesignPlan.community)).order_by(desc(DesignPlan.created_at)).offset(offset).limit(page_size).all()

    items = []
    for p in plans:
        items.append(DesignPlanResponse(
            id=p.id,
            community_id=p.community_id,
            title=p.title,
            description=p.description,
            content=p.content,
            image=p.image,
            status=p.status,
            created_by=p.created_by,
            created_at=p.created_at,
            updated_at=p.updated_at,
            community_name=p.community.name if p.community else None,
        ).model_dump())
    
    return paginate(items, total, page, page_size)


@router.get("/plan/detail/{plan_id}")
def plan_detail(
    plan_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取规划方案详情"""
    plan = db.query(DesignPlan).options(selectinload(DesignPlan.community)).filter(DesignPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="方案不存在")

    return {
        "success": True,
        "data": DesignPlanResponse(
            id=plan.id,
            community_id=plan.community_id,
            title=plan.title,
            description=plan.description,
            content=plan.content,
            image=plan.image,
            status=plan.status,
            created_by=plan.created_by,
            created_at=plan.created_at,
            updated_at=plan.updated_at,
            community_name=plan.community.name if plan.community else None,
        ).model_dump(),
    }


@router.post("/plan/create")
def plan_create(
    request: DesignPlanCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    """创建规划方案"""
    plan = DesignPlan(
        community_id=request.community_id,
        title=request.title,
        description=request.description,
        content=request.content or "",
        image=request.image or "",
        status=request.status or "draft",
        created_by=admin_id,
        created_at=datetime.now(),
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return success_response("方案创建成功", {"id": plan.id})


@router.put("/plan/update/{plan_id}")
def plan_update(
    plan_id: int,
    request: DesignPlanUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """更新规划方案"""
    plan = db.query(DesignPlan).filter(DesignPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="方案不存在")
    
    update_data = request.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now()
    update_model_instance(plan, update_data)
    db.commit()
    return success_response("方案更新成功")


@router.post("/plan/upload-image")
def plan_upload_image(
    file: UploadFile = File(...),
    admin_id: int = Depends(get_current_admin_id),
):
    """上传图片并返回 URL"""
    # 验证文件类型
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="只支持 JPG, PNG, GIF, WEBP 格式")

    # 验证文件大小（读取内容并检查）
    file_bytes = file.file.read()
    max_size = settings.FILE_UPLOAD_MAX_MEMORY_SIZE
    if len(file_bytes) > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制（最大 {max_size // (1024 * 1024)}MB）",
        )

    # 生成唯一文件名
    ext = Path(file.filename).suffix if file.filename else ".jpg"
    new_filename = f"{uuid.uuid4().hex}{ext}"

    # 保存文件
    upload_dir = Path(settings.MEDIA_ROOT) / "plan_images"
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / new_filename

    with open(file_path, "wb") as f:
        f.write(file_bytes)
    
    # 返回访问 URL
    image_url = f"/media/plan_images/{new_filename}"
    return success_response("图片上传成功", {"url": image_url})


@router.delete("/plan/delete/{plan_id}")
def plan_delete(
    plan_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """删除规划方案"""
    plan = db.query(DesignPlan).filter(DesignPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="方案不存在")
    db.delete(plan)
    db.commit()
    return success_response("方案已删除")


# ==================== 设计图纸 CRUD ====================

@router.get("/drawing/list")
def drawing_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    project_id: Optional[int] = Query(default=None),
    drawing_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取设计图纸列表"""
    query = db.query(DesignDrawing)
    
    if project_id:
        query = query.filter(DesignDrawing.project_id == project_id)
    if drawing_type:
        query = query.filter(DesignDrawing.drawing_type == drawing_type)
    
    total = query.count()
    offset = (page - 1) * page_size
    drawings = query.options(selectinload(DesignDrawing.project)).order_by(desc(DesignDrawing.upload_date)).offset(offset).limit(page_size).all()

    items = []
    for d in drawings:
        items.append(DesignDrawingResponse(
            id=d.id,
            project_id=d.project_id,
            name=d.name,
            drawing_type=d.drawing_type,
            file_path=d.file_path,
            version=d.version,
            upload_date=d.upload_date,
            uploaded_by=d.uploaded_by,
            project_name=d.project.name if d.project else None,
        ).model_dump())

    return paginate(items, total, page, page_size)


@router.get("/drawing/detail/{drawing_id}")
def drawing_detail(
    drawing_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取设计图纸详情"""
    drawing = db.query(DesignDrawing).options(selectinload(DesignDrawing.project)).filter(DesignDrawing.id == drawing_id).first()
    if not drawing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图纸不存在")

    return {
        "success": True,
        "data": DesignDrawingResponse(
            id=drawing.id,
            project_id=drawing.project_id,
            name=drawing.name,
            drawing_type=drawing.drawing_type,
            file_path=drawing.file_path,
            version=drawing.version,
            upload_date=drawing.upload_date,
            uploaded_by=drawing.uploaded_by,
            project_name=drawing.project.name if drawing.project else None,
        ).model_dump(),
    }


@router.post("/drawing/create")
def drawing_create(
    request: DesignDrawingCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    """创建设计图纸记录"""
    drawing = DesignDrawing(
        project_id=request.project_id,
        name=request.name,
        drawing_type=request.drawing_type,
        file_path=request.file_path,
        version=request.version or "V1.0",
        upload_date=datetime.now(),
        uploaded_by=admin_id,
    )
    db.add(drawing)
    db.commit()
    db.refresh(drawing)
    return success_response("图纸记录创建成功", {"id": drawing.id})


@router.put("/drawing/update/{drawing_id}")
def drawing_update(
    drawing_id: int,
    request: DesignDrawingUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """更新设计图纸"""
    drawing = db.query(DesignDrawing).filter(DesignDrawing.id == drawing_id).first()
    if not drawing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图纸不存在")
    
    update_model_instance(drawing, request.model_dump(exclude_unset=True))
    db.commit()
    return success_response("图纸更新成功")


@router.delete("/drawing/delete/{drawing_id}")
def drawing_delete(
    drawing_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """删除设计图纸"""
    drawing = db.query(DesignDrawing).filter(DesignDrawing.id == drawing_id).first()
    if not drawing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图纸不存在")
    db.delete(drawing)
    db.commit()
    return success_response("图纸已删除")