from pydantic import BaseModel
from typing import Optional, List


class ChamberAllocationCreate(BaseModel):
    wo_id: str
    chamber_id: int
    machine_count: int = 1
    start_date: str    # YYYY-MM-DD
    end_date: str      # YYYY-MM-DD


class ChamberAllocationUpdate(BaseModel):
    machine_count: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    status: Optional[str] = None


class ChamberAllocationResponse(BaseModel):
    id: int
    wo_id: str
    chamber_id: int
    machine_count: int
    start_date: str
    end_date: str
    status: str
    created_at: Optional[str] = None
    # 关联展示字段
    chamber_name: Optional[str] = None
    project_code: Optional[str] = None
    pn_code: Optional[str] = None

    class Config:
        from_attributes = True


class ChamberAvailability(BaseModel):
    """单台温箱在指定时间窗口的可用情况"""
    chamber_id: int
    chamber_name: str
    used_machines: int          # 该窗口内已分配的机台数
    available_machines: int     # 该窗口内还可放入的机台数（按 machines_per_chamber 计算）
    is_available: bool          # 是否满足请求台数
    allocations: List[dict]     # 该窗口内已有的分配记录摘要
