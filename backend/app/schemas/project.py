from pydantic import BaseModel, Field
from typing import Optional, List


class ProductModelBase(BaseModel):
    product_code: Optional[str] = None
    product_name: Optional[str] = None
    platform_name: Optional[str] = None
    cpu_model: Optional[str] = None
    bios_version: Optional[str] = None


class ProductModelCreate(ProductModelBase):
    pass


class ProductModelResponse(ProductModelBase):
    id: int
    project_id: int

    class Config:
        from_attributes = True


class ProjectBase(BaseModel):
    project_code: str
    project_type: Optional[str] = None
    project_status: Optional[str] = "Active"
    platform_name: Optional[str] = None
    supported_memory_types: Optional[str] = None
    memory_slots: Optional[int] = None
    machine_count: Optional[int] = None
    test_cycle_days: Optional[int] = None  # 测试周期（天）
    machines_per_chamber: Optional[int] = None  # 每台温箱可放该项目几台机器
    owner_name: Optional[str] = None       # 项目负责人姓名（自由文本）
    owner_id: Optional[int] = None
    created_at: Optional[str] = None       # 创建时间 YYYY-MM-DD HH:MM
    project_year: Optional[int] = None     # 项目年份
    proj_id: Optional[str] = None          # 项目ID，1-5位唯一字符串


class ProjectCreate(ProjectBase):
    product_models: Optional[List[ProductModelCreate]] = Field(default_factory=list)


class ProjectUpdate(ProjectBase):
    id: Optional[int] = None
    product_models: Optional[List[ProductModelCreate]] = Field(default_factory=list)


class ProjectResponse(ProjectBase):
    id: int
    product_models: List[ProductModelResponse] = []

    class Config:
        from_attributes = True
