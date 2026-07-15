from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db, require_role
from app.models.sut import SUT
from pydantic import BaseModel

router = APIRouter()

class SUTCreate(BaseModel):
    name: str
    ip_address: str
    mac_address: str = None

class SUTUpdate(BaseModel):
    name: str = None
    ip_address: str = None
    mac_address: str = None
    status: str = None

class SUTOut(BaseModel):
    id: int
    name: str
    ip_address: str
    mac_address: str = None
    status: str
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[SUTOut])
def read_suts(db: Session = Depends(get_db)):
    return db.query(SUT).all()

@router.post("/", response_model=SUTOut)
def create_sut(sut_in: SUTCreate, db: Session = Depends(get_db), current_user = Depends(require_role(["SA", "LA"]))):
    # Check name duplicate
    if db.query(SUT).filter(SUT.name == sut_in.name).first():
        raise HTTPException(status_code=400, detail="SUT name already exists")
    db_sut = SUT(**sut_in.model_dump())
    db.add(db_sut)
    db.commit()
    db.refresh(db_sut)
    return db_sut

@router.put("/{sut_id}", response_model=SUTOut)
def update_sut(sut_id: int, sut_in: SUTUpdate, db: Session = Depends(get_db), current_user = Depends(require_role(["SA", "LA"]))):
    db_sut = db.query(SUT).filter(SUT.id == sut_id).first()
    if not db_sut:
        raise HTTPException(status_code=404, detail="SUT not found")
    
    update_data = sut_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_sut, key, value)
    
    db.commit()
    db.refresh(db_sut)
    return db_sut

@router.delete("/{sut_id}")
def delete_sut(sut_id: int, db: Session = Depends(get_db), current_user = Depends(require_role(["SA", "LA"]))):
    db_sut = db.query(SUT).filter(SUT.id == sut_id).first()
    if not db_sut:
        raise HTTPException(status_code=404, detail="SUT not found")
    db.delete(db_sut)
    db.commit()
    return {"message": "Deleted successfully"}
