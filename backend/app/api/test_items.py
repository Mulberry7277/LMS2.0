from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db, require_role
from app.models.test_item import TestItem
from pydantic import BaseModel

router = APIRouter()

class TestItemCreate(BaseModel):
    name: str
    command: str
    description: str = None
    estimated_minutes: int = 0

class TestItemUpdate(BaseModel):
    name: str = None
    command: str = None
    description: str = None
    estimated_minutes: int = None

class TestItemOut(BaseModel):
    id: int
    name: str
    command: str
    description: str = None
    estimated_minutes: int = 0
    
    class Config:
        from_attributes = True

@router.get("/", response_model=List[TestItemOut])
def read_test_items(db: Session = Depends(get_db)):
    return db.query(TestItem).all()

@router.post("/", response_model=TestItemOut)
def create_test_item(item_in: TestItemCreate, db: Session = Depends(get_db), current_user = Depends(require_role(["SA", "LA"]))):
    if db.query(TestItem).filter(TestItem.name == item_in.name).first():
        raise HTTPException(status_code=400, detail="TestItem name already exists")
    db_item = TestItem(**item_in.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@router.put("/{item_id}", response_model=TestItemOut)
def update_test_item(item_id: int, item_in: TestItemUpdate, db: Session = Depends(get_db), current_user = Depends(require_role(["SA", "LA"]))):
    db_item = db.query(TestItem).filter(TestItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="TestItem not found")
    
    update_data = item_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item

@router.delete("/{item_id}")
def delete_test_item(item_id: int, db: Session = Depends(get_db), current_user = Depends(require_role(["SA", "LA"]))):
    db_item = db.query(TestItem).filter(TestItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="TestItem not found")
    db.delete(db_item)
    db.commit()
    return {"message": "Deleted successfully"}
