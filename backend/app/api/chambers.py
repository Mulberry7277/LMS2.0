from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.deps import require_role, get_current_user
from app.schemas.chamber import ChamberCreate, ChamberUpdate, ChamberResponse
from app.models.chamber import Chamber
from app.models.user import User

router = APIRouter(prefix="/chambers", tags=["Chambers"])


@router.post("", response_model=ChamberResponse)
def create_chamber(
    chamber_data: ChamberCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    existing_chamber = db.query(Chamber).filter(Chamber.name == chamber_data.name).first()
    if existing_chamber:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="温箱名称已存在"
        )
    new_chamber = Chamber(name=chamber_data.name, status=chamber_data.status)
    db.add(new_chamber)
    db.commit()
    db.refresh(new_chamber)
    return new_chamber


@router.get("", response_model=List[ChamberResponse])
def list_chambers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Chamber).offset(skip).limit(limit).all()


@router.get("/{chamber_id}", response_model=ChamberResponse)
def get_chamber(
    chamber_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    chamber = db.query(Chamber).filter(Chamber.id == chamber_id).first()
    if not chamber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="温箱不存在")
    return chamber


@router.put("/{chamber_id}", response_model=ChamberResponse)
def update_chamber(
    chamber_id: int,
    chamber_data: ChamberUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    chamber = db.query(Chamber).filter(Chamber.id == chamber_id).first()
    if not chamber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="温箱不存在")

    # 名称唯一性检查（排除自身）
    if chamber_data.name and chamber_data.name != chamber.name:
        conflict = db.query(Chamber).filter(Chamber.name == chamber_data.name).first()
        if conflict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="温箱名称已存在"
            )

    update_dict = chamber_data.model_dump(exclude_none=True)
    for key, value in update_dict.items():
        setattr(chamber, key, value)

    db.commit()
    db.refresh(chamber)
    return chamber


@router.delete("/{chamber_id}")
def delete_chamber(
    chamber_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    chamber = db.query(Chamber).filter(Chamber.id == chamber_id).first()
    if not chamber:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="温箱不存在")

    # 检查是否有进行中的占用记录
    from app.models.chamber_allocation import ChamberAllocation
    active_allocs = db.query(ChamberAllocation).filter(
        ChamberAllocation.chamber_id == chamber_id,
        ChamberAllocation.status.in_(["planned", "in_progress"])
    ).count()
    if active_allocs > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"温箱「{chamber.name}」当前有 {active_allocs} 条有效占用记录，无法删除"
        )

    db.delete(chamber)
    db.commit()
    return {"message": f"温箱「{chamber.name}」已删除"}
