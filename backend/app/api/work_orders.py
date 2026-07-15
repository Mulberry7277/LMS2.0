from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
import random
from app.core.database import get_db
from app.core.deps import require_role, get_current_user
from app.schemas.work_order import WorkOrderCreate, WorkOrderUpdate, WorkOrderResponse, WorkOrderDetail, WorkOrderRemarkCreate, WorkOrderRemarkResponse
from app.models.work_order import WorkOrder
from app.models.work_order_remark import WorkOrderRemark
from app.models.user import User
from app.models.product_pn import ProductPN
from app.models.project import Project
from app.models.notification import Notification
from app.models.chamber import Chamber
from app.models.chamber_allocation import ChamberAllocation
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/work-orders", tags=["Work Orders"])


@router.get("/delete-preview")
def delete_preview(
    ids: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA")),
):
    """
    预览删除一组WO后受影响的Planning WO列表
    ids: 逗号分隔的工单ID字符串
    影响范围：所有 start_date >= 所有待删除WO中最早开始日期 的Planning WO
    """
    id_list = [i.strip() for i in ids.split(",") if i.strip()]
    if not id_list:
        raise HTTPException(status_code=400, detail="未提供工单ID")

    wos_to_delete = db.query(WorkOrder).filter(WorkOrder.id.in_(id_list)).all()
    if not wos_to_delete:
        raise HTTPException(status_code=404, detail="选中的工单不存在")
    
    # 找到所有待删除WO中最早的开始日期作为重排起点
    valid_starts = [w.start_date for w in wos_to_delete if w.start_date]
    earliest_start = min(valid_starts) if valid_starts else datetime.now().strftime("%Y-%m-%d")
    
    # 查找受影响的WO（排除所有待删除的WO）
    affected_wos = (
        db.query(WorkOrder)
        .filter(
            WorkOrder.status == "Planning",
            WorkOrder.start_date >= earliest_start,
            WorkOrder.id.not_in(id_list),
        )
        .order_by(WorkOrder.start_date, WorkOrder.created_at)
        .all()
    )
    
    # 返回详细信息
    result = []
    for wo in affected_wos:
        pn = db.query(ProductPN).filter(ProductPN.id == wo.pn_id).first()
        project = db.query(Project).filter(Project.id == wo.project_id).first()
        result.append({
            "id": wo.id,
            "pn_id": wo.pn_id,
            "pn_code": pn.pn_code if pn else None,
            "project_id": wo.project_id,
            "project_code": project.project_code if project else None,
            "machine_count": wo.machine_count,
            "sample_count": wo.sample_count,
            "chamber_duration_days": wo.chamber_duration_days,
            "start_date": wo.start_date,
            "end_date": wo.end_date,
            "test_cycle": get_project_test_cycle(project),
            "memory_slots": project.memory_slots if project else 1,
            "project_machine_count": project.machine_count if project else None,
            "priority": wo.priority,
        })
    
    return {
        "deleted_wo_ids": id_list,
        "earliest_start_date": earliest_start,
        "affected": result,
        "count": len(result),
    }



def generate_wo_id(db: Session) -> str:
    now = datetime.now()
    year_str = now.strftime("%y") # 2位年份，例如 "26"
    seq_name = f"WO_{year_str}"
    
    # 查找并加锁序列
    from app.models.system_sequence import SystemSequence
    seq = db.query(SystemSequence).filter(SystemSequence.name == seq_name).with_for_update().first()
    if not seq:
        seq = SystemSequence(name=seq_name, current_value=0)
        db.add(seq)
        db.flush()
    
    seq.current_value += 1
    db.flush() # Ensure it's evaluated in the current transaction
    
    seq_val_str = f"{seq.current_value:03d}"
    return f"WO{year_str}-{seq_val_str}"



def get_project_test_cycle(project) -> int:
    """获取测试周期（天）: 优先使用项目自定义值，否则按类型默认"""
    if project.test_cycle_days:
        return project.test_cycle_days
    if project.project_type and "ThinkPad" in project.project_type:
        return 9
    elif project.project_type and "DT" in project.project_type:
        return 7
    return 7  # 默认7天


def get_chamber_duration(project, custom: int = None) -> int:
    """获取温箱测试时长（天）: 优先使用WO自定义值，否则按项目类型默认
    - TDT / AIO / Tiny → 3 天
    - ThinkPad          → 6 天
    - 其他              → 3 天
    """
    if custom:
        return custom
    pt = project.project_type or ""
    if "ThinkPad" in pt:
        return 6
    if any(k in pt for k in ("TDT", "AIO", "Tiny")):
        return 3
    return 3  # 默认3天


def can_pack_bins(items: List[int], num_bins: int, bin_capacity: int) -> bool:
    """
    检查是否能将 items 分配到 num_bins 个容量为 bin_capacity 的箱中 (Python 版)
    """
    if not items:
        return True
    if any(x > bin_capacity for x in items):
        return False
    if sum(items) > num_bins * bin_capacity:
        return False

    sorted_items = sorted(items, reverse=True)
    bins = [0] * num_bins

    def backtrack(idx):
        if idx == len(sorted_items):
            return True
        item = sorted_items[idx]
        tried = set()
        for i in range(len(bins)):
            if bins[i] + item <= bin_capacity:
                if bins[i] in tried:
                    continue
                tried.add(bins[i])
                bins[i] += item
                if backtrack(idx + 1):
                    return True
                bins[i] -= item
        return False

    return backtrack(0)


def _get_chamber_occupancy_fractions(
    db: Session, start_date: str, end_date: str
) -> List[int]:
    """
    收集指定时段内所有已占用温箱的标准化容量（万分比）
    """
    allocs = (
        db.query(ChamberAllocation, Project)
        .join(WorkOrder, ChamberAllocation.wo_id == WorkOrder.id)
        .join(Project, WorkOrder.project_id == Project.id)
        .filter(
            ChamberAllocation.status != "cancelled",
            ChamberAllocation.start_date < end_date,
            ChamberAllocation.end_date > start_date,
        )
        .all()
    )
    
    occupancies = []
    for alloc, proj in allocs:
        mpc = proj.machines_per_chamber
        if mpc and mpc > 0:
            fraction = int((alloc.machine_count / mpc) * 10000 + 0.999)
            if fraction > 0:
                occupancies.append(fraction)
    return occupancies


def find_available_slot(
    db: Session, 
    project: Project, 
    pn_id: int, 
    machine_count: int, 
    sample_count: int, 
    test_cycle: int, 
    chamber_dur: int, 
    desired_start: str,
    extra_wos: List[dict] = None,
    status_filter: List[str] = None
):
    """
    寻找最早可用日期（支持机台、样品、温箱三维约束自动顺延）
    """
    try:
        candidate = datetime.strptime(desired_start, "%Y-%m-%d")
    except ValueError:
        candidate = datetime.now()

    active_chambers = db.query(Chamber).filter(Chamber.status == "active").all()
    num_chambers = len(active_chambers)
    mpc = project.machines_per_chamber or 0

    for _ in range(365):
        start_str = candidate.strftime("%Y-%m-%d")
        end_date = candidate + timedelta(days=test_cycle)
        end_str = end_date.strftime("%Y-%m-%d")
        
        c_start_str = start_str
        c_end_str = (candidate + timedelta(days=chamber_dur)).strftime("%Y-%m-%d")

        # 1. 检查机台
        statuses = status_filter or ["Planning", "In_Progress"]
        used_machines = db.query(func.sum(WorkOrder.machine_count)).filter(
            WorkOrder.project_id == project.id,
            WorkOrder.status.in_(statuses),
            WorkOrder.start_date < end_str,
            WorkOrder.end_date > start_str
        ).scalar() or 0
        
        if extra_wos:
            used_machines += sum(w['machine_count'] for w in extra_wos if w['project_id'] == project.id and w['start_date'] < end_str and w['end_date'] > start_str)

        if project.machine_count and (used_machines + machine_count) > project.machine_count:
            candidate += timedelta(days=1)
            continue

        # 2. 检查样品
        used_samples = db.query(func.sum(WorkOrder.sample_count)).filter(
            WorkOrder.pn_id == pn_id,
            WorkOrder.status.in_(statuses),
            WorkOrder.start_date < end_str,
            WorkOrder.end_date > start_str
        ).scalar() or 0
        
        if extra_wos:
            used_samples += sum(w['sample_count'] for w in extra_wos if w['pn_id'] == pn_id and w['start_date'] < end_str and w['end_date'] > start_str)

        if sample_count > 0: # 物理校验已在外面做，这里检查并发占用
            pass # 暂无 PN 库管总量校验

        # 3. 检查温箱
        if num_chambers > 0 and mpc > 0:
            occupancies = _get_chamber_occupancy_fractions(db, c_start_str, c_end_str)
            if extra_wos:
                for w in extra_wos:
                    wcs = w.get('chamber_start_date') or w['start_date']
                    wce = w.get('chamber_end_date') or w['end_date']
                    if wcs < c_end_str and wce > c_start_str:
                        w_mpc = w.get('machines_per_chamber', 0)
                        if w_mpc > 0:
                            occupancies.append(int((w['machine_count'] / w_mpc) * 10000 + 0.999))
            
            current_occupancy = int((machine_count / mpc) * 10000 + 0.999)
            if not can_pack_bins(occupancies + [current_occupancy], num_chambers, 10000):
                candidate += timedelta(days=1)
                continue

        return start_str, end_str
    
    return desired_start, (datetime.strptime(desired_start, "%Y-%m-%d") + timedelta(days=test_cycle)).strftime("%Y-%m-%d")


def _get_chamber_avail_machines(
    db: Session, chamber_id: int, project: Project,
    start_date: str, end_date: str
) -> int:
    """计算某温箱在指定窗口内的可用折算机台数 (用于 auto_assign_chambers)"""
    allocs = (
        db.query(ChamberAllocation, Project)
        .join(WorkOrder, ChamberAllocation.wo_id == WorkOrder.id)
        .join(Project, WorkOrder.project_id == Project.id)
        .filter(
            ChamberAllocation.chamber_id == chamber_id,
            ChamberAllocation.status != "cancelled",
            ChamberAllocation.start_date < end_date,
            ChamberAllocation.end_date > start_date,
        )
        .all()
    )
    
    used_fraction = 0.0
    for alloc, proj in allocs:
        mpc = proj.machines_per_chamber
        if mpc and mpc > 0:
            used_fraction += float(alloc.machine_count) / mpc
            
    avail_fraction = max(0.0, 1.0 - used_fraction)
    mpc_target = project.machines_per_chamber or 999
    # 这里允许返回浮点数以供 auto_assign_chambers 更精确地分配，或者取整
    return int(avail_fraction * mpc_target + 0.001)



def auto_assign_chambers(wo: WorkOrder, project, db: Session):
    """
    工单创建后自动将机台分配到温箱。

    策略：贪心填充，优先选空余最多的温箱，直到 wo.machine_count 台全部分配完。
    温箱占用窗口 = [start_date, start_date + chamber_duration_days)

    跳过条件：
      - 项目未配置 machines_per_chamber
      - 工单无 start_date（无排期）
    """
    if not project.machines_per_chamber or not wo.start_date:
        return

    try:
        c_start = datetime.strptime(wo.start_date, "%Y-%m-%d")
    except ValueError:
        return
    c_end = c_start + timedelta(days=wo.chamber_duration_days or get_chamber_duration(project))
    c_start_str = c_start.strftime("%Y-%m-%d")
    c_end_str   = c_end.strftime("%Y-%m-%d")

    # 计算每台 active 温箱的可用量，按可用量降序排列
    active_chambers = db.query(Chamber).filter(Chamber.status == "active").all()
    availability = []
    for chamber in active_chambers:
        avail = _get_chamber_avail_machines(db, chamber.id, project, c_start_str, c_end_str)
        if avail > 0:
            availability.append((chamber, avail))
    availability.sort(key=lambda x: -x[1])   # 空余最多的优先

    remaining = wo.machine_count or 1
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    for chamber, avail in availability:
        if remaining <= 0:
            break
        assign = min(remaining, avail)
        db.add(ChamberAllocation(
            wo_id=wo.id,
            chamber_id=chamber.id,
            machine_count=assign,
            start_date=c_start_str,
            end_date=c_end_str,
            status="planned",
            created_at=now_str,
        ))
        remaining -= assign

    if remaining > 0:
        # 理论上 check_chamber_capacity 已拦截此情况，此处仅作保险日志
        pass

    db.flush()


def calculate_estimated_completion_date(project, db: Session) -> str:
    """
    计算新WO的预计完成日期（后端兜底，前端预览时会做更完整的排程）。
    逻辑：找该项目最晚的 estimated_date，加上测试周期。
    """
    test_cycle = get_project_test_cycle(project)

    last_wo = db.query(WorkOrder).filter(
        WorkOrder.project_id == project.id,
        WorkOrder.status.in_(["Planning", "In_Progress"])
    ).order_by(WorkOrder.estimated_date.desc()).first()

    if last_wo and last_wo.estimated_date:
        try:
            start_date = datetime.strptime(last_wo.estimated_date, "%Y-%m-%d")
        except ValueError:
            start_date = datetime.now()
    else:
        start_date = datetime.now()

    estimated_date = start_date + timedelta(days=test_cycle)
    return estimated_date.strftime("%Y-%m-%d")


@router.post("", response_model=WorkOrderResponse)
def create_work_order(
    wo_data: WorkOrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("LA", "SA"))
):
    pn = db.query(ProductPN).filter(ProductPN.id == wo_data.pn_id).first()
    if not pn:
        raise HTTPException(status_code=404, detail="产品PN不存在")
    
    project = db.query(Project).filter(Project.id == wo_data.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    # 物理限制校验：样品数量不能超过单次测试上限
    if project.machine_count and project.memory_slots:
        max_samples = project.machine_count * project.memory_slots
        if wo_data.sample_count > max_samples:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"创建失败：该项目单次测试上限为 {max_samples} 个样品，请求创建 {wo_data.sample_count} 个。请减少机台数。"
            )
    
    # 获取测试周期和温箱时长
    test_cycle = get_project_test_cycle(project)
    chamber_dur = get_chamber_duration(project, wo_data.chamber_duration_days)

    # 智能寻找可用槽位 (Auto-Delay)
    desired_start = wo_data.start_date or datetime.now().strftime("%Y-%m-%d")
    final_start, final_end = find_available_slot(
        db, project, wo_data.pn_id, wo_data.machine_count, 
        wo_data.sample_count, test_cycle, chamber_dur, desired_start
    )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_wo = WorkOrder(
        id=generate_wo_id(db),
        **wo_data.model_dump(exclude={"status", "estimated_date", "chamber_duration_days", "start_date", "end_date"}),
        start_date=final_start,
        end_date=final_end,
        estimated_date=final_end,
        chamber_duration_days=chamber_dur,
        status="Planning",
        created_by=current_user.id,
        created_at=now_str
    )
    db.add(new_wo)
    db.commit()
    db.refresh(new_wo)

    # 分配温箱
    auto_assign_chambers(new_wo, project, db)
    db.commit()
    
    return new_wo



@router.get("/affected")
def get_affected_work_orders(
    wo_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("LA", "SA")),
):
    """
    给定触发 WO（实际完成晚于计划），找出所有受影响的 Planning WO：
    任意项目中、状态为 Planning、计划开始日 ≥ 触发 WO 原计划结束日。
    """
    trigger = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not trigger:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="触发工单不存在")
    if not trigger.end_date:
        return {"trigger": None, "affected": []}

    trigger_pn = db.query(ProductPN).filter(ProductPN.id == trigger.pn_id).first()
    trigger_project = db.query(Project).filter(Project.id == trigger.project_id).first()

    affected_wos = (
        db.query(WorkOrder)
        .filter(
            WorkOrder.status == "Planning",
            WorkOrder.start_date >= trigger.end_date,
        )
        .order_by(WorkOrder.start_date)
        .all()
    )

    def _test_cycle(proj):
        if proj and proj.test_cycle_days:
            return proj.test_cycle_days
        if proj and proj.project_type:
            if "ThinkPad" in proj.project_type:
                return 9
            if "DT" in proj.project_type:
                return 7
        return 7

    result = []
    for wo in affected_wos:
        pn = db.query(ProductPN).filter(ProductPN.id == wo.pn_id).first()
        proj = db.query(Project).filter(Project.id == wo.project_id).first()
        result.append({
            "id": wo.id,
            "pn_id": wo.pn_id,
            "pn_code": pn.pn_code if pn else None,
            "project_id": wo.project_id,
            "project_code": proj.project_code if proj else None,
            "machine_count": wo.machine_count,
            "sample_count": wo.sample_count,
            "chamber_duration_days": wo.chamber_duration_days,
            "start_date": wo.start_date,
            "end_date": wo.end_date,
            "test_cycle": _test_cycle(proj),
            "memory_slots": proj.memory_slots if proj else 1,
            "project_machine_count": proj.machine_count if proj else None,
        })

    return {
        "trigger": {
            "id": trigger.id,
            "pn_code": trigger_pn.pn_code if trigger_pn else None,
            "project_code": trigger_project.project_code if trigger_project else None,
            "end_date": trigger.end_date,
            "actual_end_date": trigger.actual_end_date,
            "delay_days": (
                (datetime.strptime(trigger.actual_end_date, "%Y-%m-%d") -
                 datetime.strptime(trigger.end_date, "%Y-%m-%d")).days
                if trigger.actual_end_date else 0
            ),
        },
        "affected": result,
    }


@router.post("/bulk-reschedule")
def bulk_reschedule(
    payload: List[dict],
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("LA", "SA")),
):
    """
    批量更新 Planning WO 的 start_date / end_date，并重新分配温箱。
    Body: [{"wo_id": "...", "start_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD"}, ...]
    """
    updated = []
    updated_wo_objects = []
    for item in payload:
        wo = db.query(WorkOrder).filter(WorkOrder.id == item.get("wo_id")).first()
        if not wo or wo.status != "Planning":
            continue
        if item.get("start_date"):
            wo.start_date = item["start_date"]
        if item.get("end_date"):
            wo.end_date = item["end_date"]
        updated.append(wo.id)
        updated_wo_objects.append(wo)
    
    db.flush()
    
    # 重新分配温箱
    for wo in updated_wo_objects:
        # 清除旧温箱分配
        db.query(ChamberAllocation).filter(
            ChamberAllocation.wo_id == wo.id
        ).delete(synchronize_session=False)
        
        # 重新分配
        project = db.query(Project).filter(Project.id == wo.project_id).first()
        if project and wo.start_date:
            auto_assign_chambers(wo, project, db)
    
    db.commit()
    return {"updated": len(updated), "wo_ids": updated}


@router.post("/re-optimize")
def re_optimize_work_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA")),
):
    """
    全局重排期引擎：
    基于 In_Progress WO 的资源占用情况，对所有 Planning WO 重新排期。
    - 搜索起点 = In_Progress WO 的最早 start_date（而非今天）
    - DB 查询只检查 In_Progress WO，Planning WO 资源由 extra_wos 管控
    - 温箱分配在日期确定后统一执行，避免中途 commit 导致双重计数
    """
    pending_wos = db.query(WorkOrder).filter(WorkOrder.status == "Planning").order_by(
        WorkOrder.priority.desc(),
        WorkOrder.created_at.asc()
    ).all()
    
    if not pending_wos:
        return {"updated": 0, "message": "无需要重排期的 Planning 工单"}

    # 1. 清除旧温箱分配
    pending_wo_ids = [wo.id for wo in pending_wos]
    db.query(ChamberAllocation).filter(
        ChamberAllocation.wo_id.in_(pending_wo_ids)
    ).delete(synchronize_session=False)

    # 2. 清空 Planning WO 的日期，避免 DB 查询命中旧数据
    for wo in pending_wos:
        wo.start_date = None
        wo.end_date = None
    db.flush()

    # 3. 确定搜索起点：In_Progress WO 的最早开始日期
    locked_wos = db.query(WorkOrder).filter(
        WorkOrder.status == "In_Progress"
    ).all()
    
    today_str = datetime.now().strftime("%Y-%m-%d")
    if locked_wos:
        valid_starts = [w.start_date for w in locked_wos if w.start_date]
        search_from = min(valid_starts) if valid_starts else today_str
    else:
        search_from = today_str

    # 4. simulated_wos 初始为空 —— In_Progress 资源由 DB 查询负责，不重复放入模拟池
    simulated_wos = []

    updated_count = 0

    for wo in pending_wos:
        project = db.query(Project).filter(Project.id == wo.project_id).first()
        test_cycle = get_project_test_cycle(project)
        chamber_dur = wo.chamber_duration_days or get_chamber_duration(project)

        # 使用 status_filter=["In_Progress"] 让 DB 查询只计算 In_Progress WO 的资源占用
        # Planning WO 的资源占用完全由 extra_wos (simulated_wos) 管控，消除双重计数
        new_start, new_end = find_available_slot(
            db, project, wo.pn_id, wo.machine_count, 
            wo.sample_count, test_cycle, chamber_dur, search_from,
            extra_wos=simulated_wos,
            status_filter=["In_Progress"]
        )

        wo.start_date = new_start
        wo.end_date = new_end
        wo.estimated_date = new_end
        updated_count += 1

        db.add(AuditLog(
            wo_id=wo.id,
            action="AUTO_RESCHEDULE",
            details=f"全局重排期：排至 {new_start} (优先级 {wo.priority})",
            created_by=current_user.id
        ))

        # 加入模拟池（含温箱窗口信息）
        simulated_wos.append({
            "project_id": wo.project_id,
            "pn_id": wo.pn_id,
            "machine_count": wo.machine_count,
            "sample_count": wo.sample_count,
            "start_date": new_start,
            "end_date": new_end,
            "chamber_duration_days": chamber_dur,
            "machines_per_chamber": project.machines_per_chamber if project else 0,
            "chamber_start_date": new_start,
            "chamber_end_date": (datetime.strptime(new_start, "%Y-%m-%d") + timedelta(days=chamber_dur)).strftime("%Y-%m-%d"),
        })

    # 5. 日期全部确定后，统一分配温箱（避免中途 commit 导致双重计数）
    for wo in pending_wos:
        project = db.query(Project).filter(Project.id == wo.project_id).first()
        auto_assign_chambers(wo, project, db)

    db.commit()
    return {"updated": updated_count, "message": f"成功重排 {updated_count} 个工单"}


@router.get("", response_model=List[WorkOrderResponse])
def list_work_orders(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(WorkOrder).options(
        joinedload(WorkOrder.pn),
        joinedload(WorkOrder.project)
    )
    
    if status:
        query = query.filter(WorkOrder.status == status)
    
    work_orders_list = query.offset(skip).limit(limit).all()
    
    result = []
    for wo in work_orders_list:
        result.append(WorkOrderResponse(
            id=wo.id,
            pn_id=wo.pn_id,
            project_id=wo.project_id,
            chamber_count=wo.chamber_count,
            sample_count=wo.sample_count,
            machine_count=wo.machine_count,
            priority=wo.priority,
            status=wo.status,
            start_date=wo.start_date,
            end_date=wo.end_date,
            chamber_duration_days=wo.chamber_duration_days,
            estimated_date=wo.estimated_date,
            report_url=wo.report_url,
            created_by=wo.created_by,
            assignee_id=wo.assignee_id,
            rejection_reason=wo.rejection_reason,
            actual_start_date=wo.actual_start_date,
            actual_end_date=wo.actual_end_date,
            pn_code=wo.pn.pn_code if wo.pn else None,
            project_code=wo.project.project_code if wo.project else None,
            created_at=wo.created_at,
            remark=wo.remark,
            remark_updated_by=wo.remark_updated_by,
            remark_updated_at=wo.remark_updated_at,
            remark_updater_name=wo.remark_updater.username if wo.remark_updater else None,
            pn_memory_type=wo.pn.memory_type if wo.pn else None,
            pn_category=wo.pn.category if wo.pn else None,
            pn_capacity=wo.pn.capacity if wo.pn else None,
            pn_generation=wo.pn.generation if wo.pn else None,
            pn_frequency=wo.pn.frequency if wo.pn else None,
            pn_supplier=wo.pn.supplier if wo.pn else None,
            pn_die_wafer=wo.pn.die_wafer_tech_package if wo.pn else None,
            pn_fru=wo.pn.fru if wo.pn else None,

        ))

    
    return result





@router.post("/delete-and-apply")
def delete_and_apply_reschedule(
    payload: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA")),
):
    """
    删除一组WO并应用排期更新
    payload: {
        "wo_ids": ["id1", "id2", ...],
        "reschedule_data": [{"wo_id": "...", "start_date": "...", "end_date": "..."}, ...]
    }
    """
    id_list = payload.get("wo_ids", [])
    reschedule_list = payload.get("reschedule_data", [])

    if not id_list:
        raise HTTPException(status_code=400, detail="未提供待删除工单ID")
    
    # 1. 删除所有指定的WO
    db.query(WorkOrder).filter(WorkOrder.id.in_(id_list)).delete(synchronize_session=False)
    db.flush()
    
    # 2. 更新受影响的WO日期
    updated_wo_objects = []
    for item in reschedule_list:
        wo = db.query(WorkOrder).filter(WorkOrder.id == item.get("wo_id")).first()
        if not wo or wo.status != "Planning":
            continue
        if item.get("start_date"):
            wo.start_date = item["start_date"]
        if item.get("end_date"):
            wo.end_date = item["end_date"]
        updated_wo_objects.append(wo)
    
    db.flush()
    
    # 3. 重新分配温箱
    for wo in updated_wo_objects:
        # 清除旧温箱分配
        db.query(ChamberAllocation).filter(
            ChamberAllocation.wo_id == wo.id
        ).delete(synchronize_session=False)
        
        # 重新分配
        project = db.query(Project).filter(Project.id == wo.project_id).first()
        if project and wo.start_date:
            auto_assign_chambers(wo, project, db)
    
    db.commit()
    return {
        "deleted_count": len(id_list),
        "updated_count": len(updated_wo_objects),
        "message": f"成功删除 {len(id_list)} 个工单并重排 {len(updated_wo_objects)} 个工单"
    }


@router.get("/{wo_id}", response_model=WorkOrderDetail)
def get_work_order(
    wo_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work Order not found"
        )
    
    remarks_data = []
    for r in wo.remarks:
        remarks_data.append({
            "id": r.id,
            "wo_id": r.wo_id,
            "content": r.content,
            "created_by": r.created_by,
            "created_at": r.created_at,
            "creator": {"id": r.creator.id, "username": r.creator.username, "role": r.creator.role} if r.creator else None
        })

    return WorkOrderDetail(
        id=wo.id,
        pn_id=wo.pn_id,
        project_id=wo.project_id,
        chamber_count=wo.chamber_count,
        sample_count=wo.sample_count,
        machine_count=wo.machine_count,
        priority=wo.priority,
        status=wo.status,
        start_date=wo.start_date,
        end_date=wo.end_date,
        chamber_duration_days=wo.chamber_duration_days,
        estimated_date=wo.estimated_date,
        report_url=wo.report_url,
        created_by=wo.created_by,
        assignee_id=wo.assignee_id,
        rejection_reason=wo.rejection_reason,
        actual_start_date=wo.actual_start_date,
        actual_end_date=wo.actual_end_date,
        created_at=wo.created_at,
        pn={"id": wo.pn.id, "pn_code": wo.pn.pn_code, "category": wo.pn.category} if wo.pn else None,
        project={"id": wo.project.id, "project_code": wo.project.project_code, "owner_id": wo.project.owner_id} if wo.project else None,
        creator={"id": wo.creator.id, "username": wo.creator.username, "role": wo.creator.role} if wo.creator else None,
        assignee={"id": wo.assignee.id, "username": wo.assignee.username, "role": wo.assignee.role} if wo.assignee else None,
        remark=wo.remark,
        remark_updated_by=wo.remark_updated_by,
        remark_updated_at=wo.remark_updated_at,
        remark_updater={"id": wo.remark_updater.id, "username": wo.remark_updater.username, "role": wo.remark_updater.role} if wo.remark_updater else None,
        remarks=remarks_data,
        pn_memory_type=wo.pn.memory_type if wo.pn else None,
        pn_category=wo.pn.category if wo.pn else None,
        pn_capacity=wo.pn.capacity if wo.pn else None,
        pn_generation=wo.pn.generation if wo.pn else None,
        pn_frequency=wo.pn.frequency if wo.pn else None,
        pn_supplier=wo.pn.supplier if wo.pn else None,
        pn_die_wafer=wo.pn.die_wafer_tech_package if wo.pn else None,
        pn_fru=wo.pn.fru if wo.pn else None,
    )

@router.post("/{wo_id}/remarks", response_model=WorkOrderRemarkResponse)
def add_work_order_remark(
    wo_id: str,
    remark_in: WorkOrderRemarkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work Order not found"
        )
    
    new_remark = WorkOrderRemark(
        wo_id=wo_id,
        content=remark_in.content,
        created_by=current_user.id,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(new_remark)
    db.commit()
    db.refresh(new_remark)
    
    return {
        "id": new_remark.id,
        "wo_id": new_remark.wo_id,
        "content": new_remark.content,
        "created_by": new_remark.created_by,
        "created_at": new_remark.created_at,
        "creator": {"id": current_user.id, "username": current_user.username, "role": current_user.role}
    }

@router.delete("/{wo_id}/remarks/{remark_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work_order_remark(
    wo_id: str,
    remark_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    remark = db.query(WorkOrderRemark).filter(WorkOrderRemark.id == remark_id, WorkOrderRemark.wo_id == wo_id).first()
    if not remark:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Remark not found"
        )
    
    db.delete(remark)
    db.commit()
    return None





@router.put("/{wo_id}", response_model=WorkOrderResponse)
def update_work_order(
    wo_id: str,
    wo_update: WorkOrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work Order not found"
        )
    
    update_data = wo_update.model_dump(exclude_unset=True)
    
    if wo_update.status == "In_Progress" and wo.status == "Planning":
        if current_user.role != "LT":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only Lab Testers can claim tasks"
            )
        update_data["assignee_id"] = current_user.id

    if wo_update.status == "Planning" and wo.status == "In_Progress":
        if current_user.role != "LT":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only Lab Testers can return tasks"
            )
        update_data["assignee_id"] = None
        update_data["actual_start_date"] = None

    if "remark" in update_data:
        update_data["remark_updated_by"] = current_user.id
        update_data["remark_updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")

    for field, value in update_data.items():
        setattr(wo, field, value)


    db.commit()
    db.refresh(wo)

    # ── 延期预警通知：提交报告时检测实际结束日 vs 计划结束日 ──────────
    if wo_update.status == "Reviewing" and wo_update.actual_end_date and wo.end_date:
        try:
            actual_end = datetime.strptime(wo_update.actual_end_date, "%Y-%m-%d")
            planned_end = datetime.strptime(wo.end_date, "%Y-%m-%d")
            delay_days = (actual_end - planned_end).days
            if delay_days > 2:
                pn = db.query(ProductPN).filter(ProductPN.id == wo.pn_id).first()
                project = db.query(Project).filter(Project.id == wo.project_id).first()
                pn_code = pn.pn_code if pn else wo.pn_id
                proj_code = project.project_code if project else wo.project_id
                msg = (
                    f"⚠️ 工单 {wo.id} 延期 {delay_days} 天：{pn_code} × {proj_code} "
                    f"实际结束 {wo_update.actual_end_date}，计划结束 {wo.end_date}。"
                    f"后续 Planning 工单可能受影响，请评估是否需要重新排期。"
                )
                la_users = db.query(User).filter(User.role == "LA").all()
                for la in la_users:
                    notif = Notification(
                        user_id=la.id,
                        message=msg,
                        related_wo=wo.id,
                        is_read=0,
                        notification_type="delay",
                    )
                    db.add(notif)
                db.commit()
        except Exception:
            pass  # 通知失败不影响主流程
    
    pn = db.query(ProductPN).filter(ProductPN.id == wo.pn_id).first()
    project = db.query(Project).filter(Project.id == wo.project_id).first()
    
    return WorkOrderResponse(
        id=wo.id,
        pn_id=wo.pn_id,
        project_id=wo.project_id,
        chamber_count=wo.chamber_count,
        sample_count=wo.sample_count,
        machine_count=wo.machine_count,
        status=wo.status,
        start_date=wo.start_date,
        end_date=wo.end_date,
        chamber_duration_days=wo.chamber_duration_days,
        estimated_date=wo.estimated_date,
        report_url=wo.report_url,
        created_by=wo.created_by,
        assignee_id=wo.assignee_id,
        rejection_reason=wo.rejection_reason,
        actual_start_date=wo.actual_start_date,
        actual_end_date=wo.actual_end_date,
        pn_code=pn.pn_code if pn else None,
        project_code=project.project_code if project else None,
        created_at=wo.created_at
    )






@router.delete("/{wo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work_order(
    wo_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Work Order not found"
        )
    
    db.delete(wo)
    db.commit()
    
    return None


@router.post("/{wo_id}/archive")
def archive_work_order(
    wo_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    """
    归档工单：
    1. 只能归档非 Closed 状态的工单
    2. 将状态改为 Archived
    3. 清除温箱分配记录
    """
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(status_code=404, detail="Work Order not found")
    
    if wo.status == "Closed":
        raise HTTPException(status_code=400, detail="已完成的工单不能归档")
    
    if wo.status == "Archived":
        return {"message": "工单已在归档状态"}

    # 1. 清除温箱分配记录
    db.query(ChamberAllocation).filter(ChamberAllocation.wo_id == wo.id).delete()
    
    # 2. 更新状态
    old_status = wo.status
    wo.status = "Archived"
    
    # 3. 记录日志
    db.add(AuditLog(
        created_by=current_user.id,
        wo_id=wo.id,
        action="Archive Work Order",
        details=f"Status changed from {old_status} to Archived. Resources released."
    ))

    
    db.commit()
    
    return {"message": f"工单 {wo_id} 已归档，资源已释放"}
