from fastapi import APIRouter, Depends, HTTPException, Query, status as http_status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.deps import require_role, get_current_user
from app.schemas.chamber_allocation import (
    ChamberAllocationCreate,
    ChamberAllocationUpdate,
    ChamberAllocationResponse,
    ChamberAvailability,
)
from app.models.chamber_allocation import ChamberAllocation
from app.models.chamber import Chamber
from app.models.work_order import WorkOrder
from app.models.project import Project
from app.models.user import User

router = APIRouter(prefix="/chamber-allocations", tags=["Chamber Allocations"])


# ─────────────────────────────────────────────
# 内部工具
# ─────────────────────────────────────────────

def _dates_overlap(s1: str, e1: str, s2: str, e2: str) -> bool:
    """判断两个日期区间 [s1,e1) 和 [s2,e2) 是否重叠"""
    return s1 < e2 and s2 < e1


def _used_machines_in_window(db: Session, chamber_id: int, start_date: str, end_date: str,
                              exclude_allocation_id: int = None) -> int:
    """统计某温箱在指定窗口内已占用的机器台数（不含 cancelled）"""
    q = db.query(ChamberAllocation).filter(
        ChamberAllocation.chamber_id == chamber_id,
        ChamberAllocation.status != "cancelled",
        ChamberAllocation.start_date < end_date,
        ChamberAllocation.end_date > start_date,
    )
    if exclude_allocation_id:
        q = q.filter(ChamberAllocation.id != exclude_allocation_id)
    allocs = q.all()
    return sum(a.machine_count for a in allocs)


def _build_response(alloc: ChamberAllocation) -> dict:
    wo = alloc.work_order
    return {
        "id": alloc.id,
        "wo_id": alloc.wo_id,
        "chamber_id": alloc.chamber_id,
        "machine_count": alloc.machine_count,
        "start_date": alloc.start_date,
        "end_date": alloc.end_date,
        "status": alloc.status,
        "created_at": alloc.created_at,
        "chamber_name": alloc.chamber.name if alloc.chamber else None,
        "project_code": wo.project.project_code if wo and wo.project else None,
        "pn_code": wo.pn.pn_code if wo and wo.pn else None,
    }


# ─────────────────────────────────────────────
# CRUD
# ─────────────────────────────────────────────

@router.post("", response_model=ChamberAllocationResponse)
def create_allocation(
    data: ChamberAllocationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("LA", "SA")),
):
    """为某个 WO 分配温箱资源"""
    # 校验 WO 存在
    wo = db.query(WorkOrder).filter(WorkOrder.id == data.wo_id).first()
    if not wo:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, detail="工单不存在")

    # 校验温箱存在
    chamber = db.query(Chamber).filter(Chamber.id == data.chamber_id).first()
    if not chamber:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, detail="温箱不存在")

    # 获取项目 machines_per_chamber（若未设置则视为无限制）
    project = db.query(Project).filter(Project.id == wo.project_id).first()
    machines_per_chamber = project.machines_per_chamber if project else None

    # 容量检查
    if machines_per_chamber:
        used = _used_machines_in_window(db, data.chamber_id, data.start_date, data.end_date)
        if used + data.machine_count > machines_per_chamber:
            raise HTTPException(
                http_status.HTTP_409_CONFLICT,
                detail=(
                    f"温箱「{chamber.name}」在 {data.start_date} ~ {data.end_date} 期间容量不足："
                    f"已占用 {used} 台，项目上限 {machines_per_chamber} 台，"
                    f"本次申请 {data.machine_count} 台"
                ),
            )

    new_alloc = ChamberAllocation(
        wo_id=data.wo_id,
        chamber_id=data.chamber_id,
        machine_count=data.machine_count,
        start_date=data.start_date,
        end_date=data.end_date,
        status="planned",
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    db.add(new_alloc)
    db.commit()
    db.refresh(new_alloc)
    return _build_response(new_alloc)


@router.get("", response_model=List[ChamberAllocationResponse])
def list_allocations(
    wo_id: Optional[str] = Query(None),
    chamber_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),   # 过滤：与该日期之后有重叠
    end_date: Optional[str] = Query(None),     # 过滤：与该日期之前有重叠
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """列出温箱占用记录，支持多维度过滤"""
    q = db.query(ChamberAllocation)
    if wo_id:
        q = q.filter(ChamberAllocation.wo_id == wo_id)
    if chamber_id:
        q = q.filter(ChamberAllocation.chamber_id == chamber_id)
    if status:
        q = q.filter(ChamberAllocation.status == status)
    if start_date:
        q = q.filter(ChamberAllocation.end_date > start_date)
    if end_date:
        q = q.filter(ChamberAllocation.start_date < end_date)
    allocs = q.order_by(ChamberAllocation.start_date).all()
    return [_build_response(a) for a in allocs]


@router.get("/availability", response_model=List[ChamberAvailability])
def check_availability(
    project_id: int = Query(..., description="用于读取 machines_per_chamber"),
    machine_count: int = Query(..., description="需要放入的机器台数"),
    start_date: str = Query(..., description="YYYY-MM-DD"),
    end_date: str = Query(..., description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    查询所有温箱在指定时间窗口内的可用情况。
    返回每台温箱的剩余容量，以及是否能容纳 machine_count 台机器。
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, detail="项目不存在")

    machines_per_chamber = project.machines_per_chamber  # 可能为 None

    chambers = db.query(Chamber).filter(Chamber.status == "active").all()
    result = []

    for chamber in chambers:
        used = _used_machines_in_window(db, chamber.id, start_date, end_date)

        capacity = machines_per_chamber
        available = max(0, capacity - used)
        is_available = available >= machine_count

        # 收集该窗口内的占用摘要
        allocs_in_window = db.query(ChamberAllocation).filter(
            ChamberAllocation.chamber_id == chamber.id,
            ChamberAllocation.status != "cancelled",
            ChamberAllocation.start_date < end_date,
            ChamberAllocation.end_date > start_date,
        ).all()

        alloc_summaries = [
            {
                "allocation_id": a.id,
                "wo_id": a.wo_id,
                "machine_count": a.machine_count,
                "start_date": a.start_date,
                "end_date": a.end_date,
                "status": a.status,
            }
            for a in allocs_in_window
        ]

        result.append(ChamberAvailability(
            chamber_id=chamber.id,
            chamber_name=chamber.name,
            used_machines=used,
            available_machines=available,
            is_available=is_available,
            allocations=alloc_summaries,
        ))

    # 可用的排在前面
    result.sort(key=lambda x: (not x.is_available, x.used_machines))
    return result


@router.get("/{allocation_id}", response_model=ChamberAllocationResponse)
def get_allocation(
    allocation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alloc = db.query(ChamberAllocation).filter(ChamberAllocation.id == allocation_id).first()
    if not alloc:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, detail="分配记录不存在")
    return _build_response(alloc)


@router.patch("/{allocation_id}", response_model=ChamberAllocationResponse)
def update_allocation(
    allocation_id: int,
    data: ChamberAllocationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("LA", "SA")),
):
    """更新分配记录（可修改机台数、日期、状态）"""
    alloc = db.query(ChamberAllocation).filter(ChamberAllocation.id == allocation_id).first()
    if not alloc:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, detail="分配记录不存在")

    update_data = data.model_dump(exclude_none=True)

    # 若修改了机台数或日期，重新做容量检查
    new_machine_count = update_data.get("machine_count", alloc.machine_count)
    new_start = update_data.get("start_date", alloc.start_date)
    new_end = update_data.get("end_date", alloc.end_date)

    if any(k in update_data for k in ("machine_count", "start_date", "end_date")):
        wo = alloc.work_order
        project = db.query(Project).filter(Project.id == wo.project_id).first()
        machines_per_chamber = project.machines_per_chamber if project else None
        if machines_per_chamber:
            used = _used_machines_in_window(
                db, alloc.chamber_id, new_start, new_end,
                exclude_allocation_id=allocation_id
            )
            if used + new_machine_count > machines_per_chamber:
                chamber = db.query(Chamber).filter(Chamber.id == alloc.chamber_id).first()
                raise HTTPException(
                    http_status.HTTP_409_CONFLICT,
                    detail=(
                        f"温箱「{chamber.name}」在 {new_start} ~ {new_end} 期间容量不足："
                        f"已占用 {used} 台，项目上限 {machines_per_chamber} 台"
                    ),
                )

    for key, value in update_data.items():
        setattr(alloc, key, value)

    db.commit()
    db.refresh(alloc)
    return _build_response(alloc)


@router.delete("/{allocation_id}")
def delete_allocation(
    allocation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("LA", "SA")),
):
    """删除（取消）温箱分配记录"""
    alloc = db.query(ChamberAllocation).filter(ChamberAllocation.id == allocation_id).first()
    if not alloc:
        raise HTTPException(http_status.HTTP_404_NOT_FOUND, detail="分配记录不存在")
    db.delete(alloc)
    db.commit()
    return {"message": "分配记录已删除"}
