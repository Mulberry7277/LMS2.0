from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class WorkOrderRemarkCreate(BaseModel):
    content: str


class WorkOrderRemarkResponse(BaseModel):
    id: int
    wo_id: str
    content: str
    created_by: int
    created_at: str
    creator: Optional[dict] = None

    class Config:
        from_attributes = True


class WorkOrderBase(BaseModel):
    pn_id: int
    project_id: int
    chamber_count: int = 1
    sample_count: int = 1
    machine_count: int = 1
    priority: int = 1
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    chamber_duration_days: Optional[int] = None  # 温箱测试时长（天），None=按项目类型默认


class WorkOrderCreate(WorkOrderBase):
    pass


class WorkOrderUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[int] = None
    estimated_date: Optional[str] = None
    report_url: Optional[str] = None
    assignee_id: Optional[int] = None
    rejection_reason: Optional[str] = None
    actual_start_date: Optional[str] = None   # 测试员认领时写入
    actual_end_date: Optional[str] = None     # 测试员提交报告时写入
    remark: Optional[str] = None



class WorkOrderResponse(WorkOrderBase):
    id: str
    status: str
    estimated_date: Optional[str] = None
    report_url: Optional[str] = None
    created_by: int
    assignee_id: Optional[int] = None
    rejection_reason: Optional[str] = None
    actual_start_date: Optional[str] = None
    actual_end_date: Optional[str] = None
    pn_code: Optional[str] = None
    project_code: Optional[str] = None
    created_at: Optional[str] = None
    remark: Optional[str] = None
    remark_updated_by: Optional[int] = None
    remark_updated_at: Optional[str] = None
    remark_updater_name: Optional[str] = None
    # PN 详情字段（用于列表页悬停预览）
    pn_memory_type: Optional[str] = None
    pn_category: Optional[str] = None
    pn_capacity: Optional[str] = None
    pn_generation: Optional[str] = None
    pn_frequency: Optional[str] = None
    pn_supplier: Optional[str] = None
    pn_die_wafer: Optional[str] = None
    pn_fru: Optional[str] = None

    class Config:
        from_attributes = True



class WorkOrderDetail(WorkOrderResponse):
    pn: dict
    project: dict
    creator: dict
    assignee: Optional[dict] = None
    remark_updater: Optional[dict] = None
    remarks: Optional[List[WorkOrderRemarkResponse]] = []


