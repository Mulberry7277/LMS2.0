from pydantic import BaseModel
from typing import Optional, List


class ProductPNBase(BaseModel):
    pn_code: str
    fru: Optional[str] = None
    memory_type: Optional[str] = None
    capacity: Optional[str] = None
    generation: Optional[str] = None
    frequency: Optional[str] = None
    name: Optional[str] = None
    supplier: Optional[str] = None
    supplier_part_number: Optional[str] = None
    die_wafer_tech_package: Optional[str] = None
    category: Optional[str] = None


class ProductPNCreate(ProductPNBase):
    pass


class ProductPNResponse(ProductPNBase):
    id: int
    
    class Config:
        from_attributes = True


class ProductPNListResponse(BaseModel):
    data: List[ProductPNResponse]
    total: int


class ProductPNImport(BaseModel):
    """用于Excel导入的数据模型"""
    pn_code: str
    fru: Optional[str] = None
    memory_type: Optional[str] = None
    capacity: Optional[str] = None
    generation: Optional[str] = None
    frequency: Optional[str] = None
    name: Optional[str] = None
    supplier: Optional[str] = None
    supplier_part_number: Optional[str] = None
    die_wafer_tech_package: Optional[str] = None
    category: Optional[str] = None


class ProductPNBatchImport(BaseModel):
    """批量导入模型"""
    pns: list[ProductPNImport]
