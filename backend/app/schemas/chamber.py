from pydantic import BaseModel
from typing import Optional


class ChamberBase(BaseModel):
    name: str
    status: str = "active"


class ChamberCreate(ChamberBase):
    pass


class ChamberUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None


class ChamberResponse(ChamberBase):
    id: int

    class Config:
        from_attributes = True
