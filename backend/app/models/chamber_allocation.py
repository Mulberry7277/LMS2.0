from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship, backref
from app.core.database import Base


class ChamberAllocation(Base):
    __tablename__ = "chamber_allocations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(String(50), ForeignKey("work_orders.id", ondelete="CASCADE"), nullable=False, index=True)
    chamber_id = Column(Integer, ForeignKey("chambers.id", ondelete="CASCADE"), nullable=False, index=True)
    machine_count = Column(Integer, nullable=False, default=1)   # 该WO在此温箱中的机器台数
    start_date = Column(String(25), nullable=False)              # 进箱日期 YYYY-MM-DD
    end_date = Column(String(25), nullable=False)                # 出箱日期 YYYY-MM-DD
    # planned=已排期 / in_progress=进行中 / completed=已完成 / cancelled=已取消
    status = Column(String(20), nullable=False, default="planned")
    created_at = Column(String(20), nullable=True)               # 格式: YYYY-MM-DD HH:MM

    work_order = relationship("WorkOrder", backref=backref("chamber_allocations", cascade="all, delete-orphan"))
    chamber = relationship("Chamber", backref=backref("allocations", cascade="all, delete-orphan"))
