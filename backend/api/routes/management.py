"""
管理类 API 路由
严格匹配 MySQL 数据库实际列名 (100% DB-schema aligned)
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import desc, func
from datetime import datetime, date

from database import get_db
from models import (
    RenewalProject, ProjectProgress, FundRecord,
    ComplianceCheck, DataReport, ApprovalRequest, HiddenDangerScan,
    AdminUser, Community, Contract,
)
from schemas.community import RenewalProjectCreate, RenewalProjectUpdate, RenewalProjectResponse
from schemas.management import (
    ProgressCreate, ProgressResponse,
    FundRecordCreate, FundRecordUpdate, FundRecordApprove, FundRecordResponse,
    ComplianceCheckCreate, ComplianceCheckUpdate, ComplianceCheckResponse,
    DataReportCreate, DataReportUpdate, DataReportApprove, DataReportResponse,
    ApprovalRequestCreate, ApprovalRequestApprove, ApprovalRequestResponse,
    HiddenDangerScanCreate, HiddenDangerScanUpdate, HiddenDangerScanResolve, HiddenDangerScanResponse,
)
from schemas.contract import ContractCreate, ContractUpdate, ContractResponse
from auth import require_admin, get_current_admin_id
from utils import paginate, success_response, update_model_instance

router = APIRouter(prefix="/api/management", tags=["管理功能"])

# ===================== 类型映射字典（英文->中文）=====================
PROJECT_TYPE_MAP = {
    "elevator": "加装电梯",
    "parking": "停车场改造",
    "greenery": "绿化改造",
    "facade": "外立面改造",
    "pipe": "管网改造",
    "security": "安防设施",
    "accessibility": "无障碍设施",
    "other": "其他",
}

EXPENSE_TYPE_MAP = {
    "labor": "人工费",
    "material": "材料费",
    "equipment": "设备费",
    "management": "管理费",
    "design": "设计费",
    "inspection": "检测费",
    "maintenance": "维护费",
    "other": "其他费用",
}


# ===================== 改造项目CRUD RenewalProject =====================
# DB 实际列: id, community_id, name, project_type, budget, progress, ai_assessment, start_date, end_date, created_at, updated_at
@router.get("/project/list")
def project_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    community_id: Optional[int] = Query(default=None),
    project_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    keyword: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(RenewalProject)
    if community_id:
        query = query.filter(RenewalProject.community_id == community_id)
    if project_type:
        query = query.filter(RenewalProject.project_type == project_type)
    if status_filter:
        query = query.filter(RenewalProject.progress == status_filter)
    if keyword:
        query = query.filter(RenewalProject.name.contains(keyword))

    total = query.count()
    offset = (page - 1) * page_size
    projects = query.options(selectinload(RenewalProject.community)).order_by(desc(RenewalProject.created_at)).offset(offset).limit(page_size).all()

    items = []
    for p in projects:
        items.append(RenewalProjectResponse(
            id=p.id, community_id=p.community_id, name=p.name,
            project_type=p.project_type or "", budget=float(p.budget) if p.budget else None,
            progress=p.progress or "pending", ai_assessment=p.ai_assessment or "",
            start_date=p.start_date, end_date=p.end_date,
            created_at=p.created_at, updated_at=p.updated_at,
            community_name=p.community.name if p.community else None,
        ).model_dump())
    return paginate(items, total, page, page_size)


@router.get("/project/all")
def project_all(
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取所有项目（精简列表，供下拉选择等场景使用）"""
    projects = db.query(RenewalProject).order_by(desc(RenewalProject.created_at)).all()
    items = [
        {
            "id": p.id,
            "community_id": p.community_id,
            "name": p.name,
            "project_type": p.project_type or "",
            "progress": p.progress or "pending",
        }
        for p in projects
    ]
    return {"success": True, "data": items}


@router.get("/project/detail/{project_id}")
def project_detail(
    project_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    p = db.query(RenewalProject).options(selectinload(RenewalProject.community)).filter(RenewalProject.id == project_id).first()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")
    return {
        "success": True,
        "data": RenewalProjectResponse(
            id=p.id, community_id=p.community_id, name=p.name,
            project_type=p.project_type or "", budget=float(p.budget) if p.budget else None,
            progress=p.progress or "pending", ai_assessment=p.ai_assessment or "",
            start_date=p.start_date, end_date=p.end_date,
            created_at=p.created_at, updated_at=p.updated_at,
            community_name=p.community.name if p.community else None,
        ).model_dump(),
    }


@router.post("/project/create")
def project_create(
    request: RenewalProjectCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    project = RenewalProject(
        community_id=request.community_id,
        name=request.name,
        project_type=request.project_type,
        budget=request.budget or 0.0,
        progress=request.progress or "pending",
        ai_assessment=request.ai_assessment or "",
        start_date=request.start_date,
        end_date=request.end_date,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return success_response("项目创建成功", {"id": project.id})


@router.put("/project/update/{project_id}")
def project_update(
    project_id: int,
    request: RenewalProjectUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    p = db.query(RenewalProject).filter(RenewalProject.id == project_id).first()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")
    update_data = request.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now()
    update_model_instance(p, update_data)
    db.commit()
    return success_response("项目更新成功")


@router.delete("/project/delete/{project_id}")
def project_delete(
    project_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    p = db.query(RenewalProject).filter(RenewalProject.id == project_id).first()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="项目不存在")
    db.delete(p)
    db.commit()
    return success_response("项目已删除")


# ===================== 项目进度管理 =====================
# DB 实际列: id, project_id, progress_stage, description, completion_percentage, images, created_at, recorded_by_id
@router.get("/progress/list")
def progress_list(
    project_id: Optional[int] = Query(default=None, description="项目ID（可选）"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(ProjectProgress)
    if project_id is not None:
        query = query.filter(ProjectProgress.project_id == project_id)
    total = query.count()
    offset = (page - 1) * page_size
    progresses = query.order_by(desc(ProjectProgress.created_at)).offset(offset).limit(page_size).all()

    items = [
        ProgressResponse(
            id=p.id, project_id=p.project_id,
            progress_stage=p.progress_stage or "",
            description=p.description or "",
            completion_percentage=p.completion_percentage or 0,
            images=p.images or "",
            recorded_by_id=p.recorded_by_id,
            created_at=p.created_at,
        ).model_dump()
        for p in progresses
    ]
    return paginate(items, total, page, page_size)


@router.post("/progress/create")
def progress_create(
    request: ProgressCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    progress = ProjectProgress(
        project_id=request.project_id,
        progress_stage=request.progress_stage,
        description=request.description,
        completion_percentage=request.completion_percentage,
        images=request.images,
        recorded_by_id=admin_id,
        created_at=datetime.now(),
    )
    db.add(progress)
    db.commit()
    db.refresh(progress)
    return success_response("进度记录创建成功", {"id": progress.id})


@router.delete("/progress/delete/{progress_id}")
def progress_delete(
    progress_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    p = db.query(ProjectProgress).filter(ProjectProgress.id == progress_id).first()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="记录不存在")
    db.delete(p)
    db.commit()
    return success_response("进度记录已删除")


# ===================== 资金记录管理 =====================
# DB 实际列: id, project_id, fund_type, expense_type, amount, description, status, approval_comment, created_at, approved_at, applicant_id, approver_id
@router.get("/fund/list")
def fund_list(
    project_id: Optional[int] = Query(default=None, description="项目ID（可选）"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    fund_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(FundRecord)
    if project_id is not None:
        query = query.filter(FundRecord.project_id == project_id)
    if fund_type:
        query = query.filter(FundRecord.fund_type == fund_type)
    if status_filter:
        query = query.filter(FundRecord.status == status_filter)

    total = query.count()
    offset = (page - 1) * page_size
    records = query.order_by(desc(FundRecord.created_at)).offset(offset).limit(page_size).all()

    items = [
        FundRecordResponse(
            id=r.id, project_id=r.project_id,
            fund_type=r.fund_type or "income",
            expense_type=r.expense_type or "",
            amount=float(r.amount) if r.amount else 0.0,
            description=r.description or "",
            status=r.status or "pending",
            approval_comment=r.approval_comment or "",
            applicant_id=r.applicant_id,
            approver_id=r.approver_id,
            approved_at=r.approved_at,
            created_at=r.created_at,
        ).model_dump()
        for r in records
    ]
    return paginate(items, total, page, page_size)


@router.post("/fund/create")
def fund_create(
    request: FundRecordCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    record = FundRecord(
        project_id=request.project_id,
        fund_type=request.fund_type,
        expense_type=request.expense_type,
        amount=request.amount,
        description=request.description,
        status="pending",
        applicant_id=admin_id,
        created_at=datetime.now(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return success_response("资金记录创建成功", {"id": record.id})


@router.put("/fund/update/{record_id}")
def fund_update(
    record_id: int,
    request: FundRecordUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    r = db.query(FundRecord).filter(FundRecord.id == record_id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="记录不存在")
    update_model_instance(r, request.model_dump(exclude_unset=True))
    db.commit()
    return success_response("资金记录更新成功")


@router.post("/fund/approve/{record_id}")
def fund_approve(
    record_id: int,
    request: FundRecordApprove,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    r = db.query(FundRecord).filter(FundRecord.id == record_id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="记录不存在")
    r.status = request.status
    r.approver_id = admin_id
    r.approved_at = datetime.now()
    r.approval_comment = request.approval_comment
    db.commit()
    return success_response(f"资金记录已{request.status}")


@router.delete("/fund/delete/{record_id}")
def fund_delete(
    record_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    r = db.query(FundRecord).filter(FundRecord.id == record_id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="记录不存在")
    db.delete(r)
    db.commit()
    return success_response("资金记录已删除")


# ===================== 合规检查 =====================
# DB 实际列: id, project_id, check_type, check_item, result, description, issues, suggestions, created_at, checked_by_id
@router.get("/check/list")
def check_list(
    project_id: int = Query(..., description="项目ID"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(ComplianceCheck).filter(ComplianceCheck.project_id == project_id)
    total = query.count()
    offset = (page - 1) * page_size
    checks = query.order_by(desc(ComplianceCheck.created_at)).offset(offset).limit(page_size).all()

    items = [
        ComplianceCheckResponse(
            id=c.id, project_id=c.project_id,
            check_type=c.check_type or "",
            check_item=c.check_item or "",
            result=c.result or "pending",
            description=c.description or "",
            issues=c.issues or "",
            suggestions=c.suggestions or "",
            checked_by_id=c.checked_by_id,
            created_at=c.created_at,
        ).model_dump()
        for c in checks
    ]
    return paginate(items, total, page, page_size)


@router.post("/check/create")
def check_create(
    request: ComplianceCheckCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    check = ComplianceCheck(
        project_id=request.project_id,
        check_type=request.check_type,
        check_item=request.check_item,
        description=request.description,
        result="pending",
        issues="",
        suggestions="",
        checked_by_id=admin_id,
        created_at=datetime.now(),
    )
    db.add(check)
    db.commit()
    db.refresh(check)
    return success_response("合规检查创建成功", {"id": check.id})


@router.put("/check/update/{check_id}")
def check_update(
    check_id: int,
    request: ComplianceCheckUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    c = db.query(ComplianceCheck).filter(ComplianceCheck.id == check_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="检查不存在")
    update_model_instance(c, request.model_dump(exclude_unset=True))
    db.commit()
    return success_response("合规检查更新成功")


@router.delete("/check/delete/{check_id}")
def check_delete(
    check_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    c = db.query(ComplianceCheck).filter(ComplianceCheck.id == check_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="检查不存在")
    db.delete(c)
    db.commit()
    return success_response("合规检查已删除")


# ===================== 数据上报 =====================
# DB 实际列: id, community_id, title, report_type, content, status, attachment, created_at, submitted_at, reporter_id
@router.get("/report/list")
def report_list(
    community_id: Optional[int] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    status_filter: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(DataReport)
    if community_id:
        query = query.filter(DataReport.community_id == community_id)
    if status_filter:
        query = query.filter(DataReport.status == status_filter)

    total = query.count()
    offset = (page - 1) * page_size
    reports = query.order_by(desc(DataReport.created_at)).offset(offset).limit(page_size).all()

    items = [
        DataReportResponse(
            id=r.id, community_id=r.community_id,
            report_type=r.report_type or "",
            title=r.title, content=r.content or "",
            status=r.status or "draft",
            attachment=r.attachment or "",
            reporter_id=r.reporter_id,
            submitted_at=r.submitted_at,
            created_at=r.created_at,
        ).model_dump()
        for r in reports
    ]
    return paginate(items, total, page, page_size)


@router.post("/report/create")
def report_create(
    request: DataReportCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    report = DataReport(
        community_id=request.community_id,
        report_type=request.report_type,
        title=request.title,
        content=request.content,
        status="draft",
        reporter_id=admin_id,
        created_at=datetime.now(),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return success_response("上报创建成功", {"id": report.id})


@router.put("/report/update/{report_id}")
def report_update(
    report_id: int,
    request: DataReportUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    r = db.query(DataReport).filter(DataReport.id == report_id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="上报不存在")
    update_model_instance(r, request.model_dump(exclude_unset=True))
    db.commit()
    return success_response("上报更新成功")


@router.post("/report/submit/{report_id}")
def report_submit(
    report_id: int,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    r = db.query(DataReport).filter(DataReport.id == report_id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="上报不存在")
    r.status = "submitted" if r.status == "draft" else r.status
    r.submitted_at = datetime.now()
    db.commit()
    return success_response("上报已提交")


@router.delete("/report/delete/{report_id}")
def report_delete(
    report_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    r = db.query(DataReport).filter(DataReport.id == report_id).first()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="上报不存在")
    db.delete(r)
    db.commit()
    return success_response("上报已删除")


# ===================== 审批请求 =====================
# DB 实际列: id, project_id, title, request_type, description, status, approval_comment, attachment, created_at, approved_at, applicant_id, approver_id
@router.get("/approval/list")
def approval_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    status_filter: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(ApprovalRequest)
    if status_filter:
        query = query.filter(ApprovalRequest.status == status_filter)

    total = query.count()
    offset = (page - 1) * page_size
    approvals = query.order_by(desc(ApprovalRequest.created_at)).offset(offset).limit(page_size).all()

    # 批量查询申请人/审批人（避免 N+1）
    user_ids = set()
    for a in approvals:
        if a.applicant_id:
            user_ids.add(a.applicant_id)
        if a.approver_id:
            user_ids.add(a.approver_id)
    users_map = {}
    if user_ids:
        users_batch = db.query(AdminUser).filter(AdminUser.id.in_(user_ids)).all()
        users_map = {u.id: u for u in users_batch}

    items = []
    for a in approvals:
        items.append(ApprovalRequestResponse(
            id=a.id, project_id=a.project_id,
            title=a.title,
            request_type=a.request_type or "",
            description=a.description or "",
            status=a.status or "pending",
            approval_comment=a.approval_comment or "",
            attachment=a.attachment or "",
            applicant_id=a.applicant_id,
            approver_id=a.approver_id,
            approved_at=a.approved_at,
            created_at=a.created_at,
            applicant_name=users_map[a.applicant_id].username if a.applicant_id and a.applicant_id in users_map else None,
            approver_name=users_map[a.approver_id].username if a.approver_id and a.approver_id in users_map else None,
        ).model_dump())
    return paginate(items, total, page, page_size)


@router.post("/approval/create")
def approval_create(
    request: ApprovalRequestCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    approval = ApprovalRequest(
        project_id=request.project_id,
        title=request.title,
        request_type=request.request_type,
        description=request.description,
        attachment=request.attachment,
        status="pending",
        applicant_id=admin_id,
        created_at=datetime.now(),
    )
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return success_response("审批请求创建成功", {"id": approval.id})


@router.post("/approval/process/{approval_id}")
def approval_process(
    approval_id: int,
    request: ApprovalRequestApprove,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    a = db.query(ApprovalRequest).filter(ApprovalRequest.id == approval_id).first()
    if not a:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="审批不存在")
    a.status = request.status
    a.approver_id = admin_id
    a.approved_at = datetime.now()
    a.approval_comment = request.approval_comment
    db.commit()
    return success_response(f"审批已{request.status}")


# ===================== 隐患扫描 =====================
# DB 实际列: id, community_id, scan_time, danger_list, risk_level, dangers_found, overall_risk, analysis_summary, priority_actions, model_file, facilities_scanned, scanned_by_id
@router.get("/danger/list")
def danger_list(
    community_id: Optional[int] = Query(default=None, description="小区ID（可选）"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    query = db.query(HiddenDangerScan)
    if community_id is not None:
        query = query.filter(HiddenDangerScan.community_id == community_id)
    total = query.count()
    offset = (page - 1) * page_size
    dangers = query.options(selectinload(HiddenDangerScan.community)).order_by(desc(HiddenDangerScan.scan_time)).offset(offset).limit(page_size).all()

    items = []
    for d in dangers:
        items.append(HiddenDangerScanResponse(
            id=d.id, community_id=d.community_id,
            scan_time=d.scan_time,
            danger_list=d.danger_list or [],
            risk_level=d.risk_level or "low",
            dangers_found=d.dangers_found or 0,
            overall_risk=d.overall_risk or "",
            analysis_summary=d.analysis_summary or "",
            priority_actions=d.priority_actions or [],
            model_file=d.model_file or "",
            facilities_scanned=d.facilities_scanned or 0,
            scanned_by_id=d.scanned_by_id,
            community_name=d.community.name if d.community else None,
        ).model_dump())
    return paginate(items, total, page, page_size)


@router.post("/danger/create")
def danger_create(
    request: HiddenDangerScanCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    danger = HiddenDangerScan(
        community_id=request.community_id,
        scan_time=datetime.now(),
        danger_list=[],
        risk_level="low",
        dangers_found=0,
        overall_risk="",
        analysis_summary="",
        priority_actions=[],
        model_file="",
        facilities_scanned=0,
        scanned_by_id=admin_id,
    )
    db.add(danger)
    db.commit()
    db.refresh(danger)
    return success_response("隐患扫描记录创建成功", {"id": danger.id})


@router.put("/danger/update/{danger_id}")
def danger_update(
    danger_id: int,
    request: HiddenDangerScanUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    d = db.query(HiddenDangerScan).filter(HiddenDangerScan.id == danger_id).first()
    if not d:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="隐患不存在")
    update_model_instance(d, request.model_dump(exclude_unset=True))
    db.commit()
    return success_response("隐患记录更新成功")


@router.post("/danger/resolve/{danger_id}")
def danger_resolve(
    danger_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """标记隐患为已解决"""
    d = db.query(HiddenDangerScan).filter(HiddenDangerScan.id == danger_id).first()
    if not d:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="隐患不存在")
    d.risk_level = "resolved"
    db.commit()
    return success_response("隐患已标记为已解决")


@router.delete("/danger/delete/{danger_id}")
def danger_delete(
    danger_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    d = db.query(HiddenDangerScan).filter(HiddenDangerScan.id == danger_id).first()
    if not d:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="隐患不存在")
    db.delete(d)
    db.commit()
    return success_response("隐患记录已删除")


# ===================== 仪表盘统计 =====================
@router.get("/dashboard")
def dashboard_stats(
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    admin_user = user_info["user"]
    target_community_id = admin_user.community_id if not admin_user.is_superuser and getattr(admin_user, 'community_id', None) else None

    communities_base = db.query(Community)
    projects_base = db.query(RenewalProject)
    if target_community_id:
        communities_base = communities_base.filter(Community.id == target_community_id)
        projects_base = projects_base.filter(RenewalProject.community_id == target_community_id)

    total_communities = communities_base.count()
    total_projects = projects_base.count()
    in_progress = projects_base.filter(RenewalProject.progress == "in_progress").count()
    completed = projects_base.filter(RenewalProject.progress == "completed").count()
    planning = projects_base.filter(RenewalProject.progress == "pending").count()

    # 资金统计
    fund_base = db.query(FundRecord)
    if target_community_id:
        fund_base = fund_base.join(RenewalProject, FundRecord.project_id == RenewalProject.id).filter(
            RenewalProject.community_id == target_community_id
        )
    total_fund = fund_base.with_entities(func.sum(FundRecord.amount)).scalar() or 0

    # 项目类型分布统计（按 project_type 字段）
    # 注意：数据库中 progress 字段的值是 planning/construction/completed
    type_stats = db.query(
        RenewalProject.project_type,
        func.sum(func.if_(RenewalProject.progress == "completed", 1, 0)).label("completed"),
        func.sum(func.if_(RenewalProject.progress == "construction", 1, 0)).label("construction"),
        func.sum(func.if_(RenewalProject.progress == "planning", 1, 0)).label("planning"),
    ).group_by(RenewalProject.project_type).having(func.count(RenewalProject.id) > 0).all()

    type_progress_stats = []
    for ts in type_stats:
        if ts.project_type:
            # 将英文项目类型转换为中文显示
            type_label = PROJECT_TYPE_MAP.get(ts.project_type, ts.project_type)
            type_progress_stats.append({
                "type": type_label,
                "completed": ts.completed or 0,
                "construction": ts.construction or 0,
                "planning": ts.planning or 0,
            })

    # 资金按类型统计（按 expense_type 字段）
    fund_by_type = db.query(
        FundRecord.expense_type,
        func.sum(FundRecord.amount).label("total")
    ).group_by(FundRecord.expense_type).having(func.sum(FundRecord.amount) > 0).all()

    fund_by_type_stats = {}
    for fb in fund_by_type:
        # 将英文资金类型转换为中文显示
        raw_type = fb.expense_type if fb.expense_type else "未分类"
        key = EXPENSE_TYPE_MAP.get(raw_type, raw_type)
        fund_by_type_stats[key] = float(fb.total) if fb.total else 0

    # 近期项目（最近 5 个）
    recent_projects_query = db.query(RenewalProject).options(selectinload(RenewalProject.community)).order_by(desc(RenewalProject.created_at)).limit(5)
    if target_community_id:
        recent_projects_query = recent_projects_query.filter(RenewalProject.community_id == target_community_id)
    recent_projects_list = recent_projects_query.all()

    recent_projects = []
    for p in recent_projects_list:
        # 将英文项目类型转换为中文显示
        type_label = PROJECT_TYPE_MAP.get(p.project_type, p.project_type) if p.project_type else "未分类"
        recent_projects.append({
            "id": p.id,
            "name": p.name,
            "community_name": p.community.name if p.community else "未知小区",
            "project_type_label": type_label,
            "progress": p.progress or "pending",
        })

    # 近期小区（最近 5 个）
    recent_communities_query = db.query(Community).order_by(desc(Community.created_at)).limit(5)
    if target_community_id:
        recent_communities_query = recent_communities_query.filter(Community.id == target_community_id)
    recent_communities_list = recent_communities_query.all()

    recent_communities = []
    for c in recent_communities_list:
        proj_count = db.query(RenewalProject).filter(RenewalProject.community_id == c.id).count()
        recent_communities.append({
            "id": c.id,
            "name": c.name,
            "projects_count": proj_count,
        })

    # 待办事项（待审批请求）
    pending_approvals_query = db.query(ApprovalRequest).filter(ApprovalRequest.status == "pending").order_by(desc(ApprovalRequest.created_at)).limit(5)
    pending_approvals_list = pending_approvals_query.all()

    # 批量查询待办事项关联的项目和小区（避免 N+1）
    approval_project_ids = [a.project_id for a in pending_approvals_list if a.project_id]
    projects_map = {}
    if approval_project_ids:
        projects_batch = db.query(RenewalProject).options(
            selectinload(RenewalProject.community)
        ).filter(RenewalProject.id.in_(approval_project_ids)).all()
        projects_map = {p.id: p for p in projects_batch}

    todo_items = []
    for a in pending_approvals_list:
        project = projects_map.get(a.project_id) if a.project_id else None
        community = project.community if project else None
        todo_items.append({
            "title": a.title,
            "community": community.name if community else "未知小区",
            "priority": "medium",
            "priority_label": "中优先级",
            "icon": "bi-file-earmark-check",
            "deadline": str(a.created_at.date()) if a.created_at else "未知",
            "link": f"/admin/approvals",
        })

    todo_count = db.query(ApprovalRequest).filter(ApprovalRequest.status == "pending").count()

    return {
        "success": True,
        "data": {
            "stats": {
                "total_communities": total_communities,
                "total_projects": total_projects,
                "total_budget": float(total_fund),
                "projects_completed": completed,
            },
            "recent_projects": recent_projects,
            "recent_communities": recent_communities,
            "todo_items": todo_items,
            "todo_count": todo_count,
            "type_progress_stats": type_progress_stats,
            "fund_by_type_stats": fund_by_type_stats,
            "total_all_fund": float(total_fund),
        },
    }


# ===================== AI 分析 =====================
@router.post("/ai-analyze")
def ai_analyze(
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    total_communities = db.query(Community).count()
    total_projects = db.query(RenewalProject).count()
    completed = db.query(RenewalProject).filter(RenewalProject.progress == "completed").count()
    in_progress = db.query(RenewalProject).filter(RenewalProject.progress == "in_progress").count()
    total_fund = db.query(func.sum(FundRecord.amount)).scalar() or 0
    total_dangers = db.query(HiddenDangerScan).count()

    completion_rate = round(completed / total_projects * 100, 1) if total_projects > 0 else 0

    recent_progress = db.query(ProjectProgress).order_by(desc(ProjectProgress.created_at)).limit(10).all()
    progress_items = [
        {"id": p.id, "project_id": p.project_id, "progress_stage": p.progress_stage or "",
         "completion_percentage": p.completion_percentage or 0, "created_at": str(p.created_at)}
        for p in recent_progress
    ]

    return {
        "success": True,
        "data": {
            "summary": {
                "total_communities": total_communities,
                "total_projects": total_projects,
                "completion_rate": completion_rate,
                "total_fund": float(total_fund),
                "total_dangers": total_dangers,
            },
            "suggestions": [
                {"type": "schedule", "content": f"当前共有 {in_progress} 个项目在建，{completed} 个已完成"},
                {"type": "fund", "content": f"累计资金流水 {total_fund:.2f} 元"},
                {"type": "safety", "content": f"共排查 {total_dangers} 处隐患记录"},
            ],
            "recent_progress": progress_items,
        },
    }


# ===================== 合同管理 Contract =====================
@router.get("/contract/list")
def contract_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    project_id: Optional[int] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    keyword: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取合同列表"""
    query = db.query(Contract)
    if project_id is not None:
        query = query.filter(Contract.project_id == project_id)
    if status_filter:
        query = query.filter(Contract.status == status_filter)
    if keyword:
        query = query.filter(
            (Contract.name.contains(keyword)) |
            (Contract.contract_no.contains(keyword))
        )

    total = query.count()
    offset = (page - 1) * page_size
    contracts = query.options(selectinload(Contract.project)).order_by(desc(Contract.created_at)).offset(offset).limit(page_size).all()

    items = []
    for c in contracts:
        item = ContractResponse(
            id=c.id,
            contract_no=c.contract_no,
            name=c.name,
            party_a=c.party_a,
            party_b=c.party_b,
            amount=float(c.amount) if c.amount else 0.0,
            sign_date=c.sign_date,
            start_date=c.start_date,
            end_date=c.end_date,
            status=c.status or "draft",
            description=c.description or "",
            attachment=c.attachment or "",
            project_id=c.project_id,
            created_by_id=c.created_by_id,
            created_at=c.created_at,
            updated_at=c.updated_at,
        ).model_dump()
        item["project_name"] = c.project.name if c.project else None
        items.append(item)

    return paginate(items, total, page, page_size)


@router.get("/contract/all")
def contract_all(
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取所有合同（精简列表）"""
    contracts = db.query(Contract).order_by(desc(Contract.created_at)).all()
    items = [
        {
            "id": c.id,
            "contract_no": c.contract_no,
            "name": c.name,
            "status": c.status or "draft",
        }
        for c in contracts
    ]
    return {"success": True, "data": items}


@router.get("/contract/detail/{contract_id}")
def contract_detail(
    contract_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """获取合同详情"""
    c = db.query(Contract).options(selectinload(Contract.project)).filter(Contract.id == contract_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="合同不存在")

    item = ContractResponse(
        id=c.id,
        contract_no=c.contract_no,
        name=c.name,
        party_a=c.party_a,
        party_b=c.party_b,
        amount=float(c.amount) if c.amount else 0.0,
        sign_date=c.sign_date,
        start_date=c.start_date,
        end_date=c.end_date,
        status=c.status or "draft",
        description=c.description or "",
        attachment=c.attachment or "",
        project_id=c.project_id,
        created_by_id=c.created_by_id,
        created_at=c.created_at,
        updated_at=c.updated_at,
    ).model_dump()
    item["project_name"] = c.project.name if c.project else None
    return {"success": True, "data": item}


@router.post("/contract/create")
def contract_create(
    request: ContractCreate,
    db: Session = Depends(get_db),
    admin_id: int = Depends(get_current_admin_id),
):
    """创建合同"""
    # 检查合同编号是否已存在
    existing = db.query(Contract).filter(Contract.contract_no == request.contract_no).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="合同编号已存在")

    contract = Contract(
        contract_no=request.contract_no,
        name=request.name,
        party_a=request.party_a,
        party_b=request.party_b,
        amount=request.amount,
        sign_date=request.sign_date or datetime.now(),
        start_date=request.start_date,
        end_date=request.end_date,
        status=request.status or "draft",
        description=request.description or "",
        attachment=request.attachment or "",
        project_id=request.project_id,
        created_by_id=admin_id,
        created_at=datetime.now(),
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)
    return success_response("合同创建成功", {"id": contract.id})


@router.put("/contract/update/{contract_id}")
def contract_update(
    contract_id: int,
    request: ContractUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """更新合同"""
    c = db.query(Contract).filter(Contract.id == contract_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="合同不存在")

    update_data = request.model_dump(exclude_unset=True)
    
    # 如果修改了合同编号，检查是否重复
    if "contract_no" in update_data:
        existing = db.query(Contract).filter(
            Contract.contract_no == update_data["contract_no"],
            Contract.id != contract_id
        ).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="合同编号已存在")

    update_model_instance(c, update_data)
    c.updated_at = datetime.now()
    db.commit()
    return success_response("合同更新成功")


@router.delete("/contract/delete/{contract_id}")
def contract_delete(
    contract_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(require_admin),
):
    """删除合同"""
    c = db.query(Contract).filter(Contract.id == contract_id).first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="合同不存在")
    db.delete(c)
    db.commit()
    return success_response("合同已删除")
