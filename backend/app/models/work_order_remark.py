from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class WorkOrderRemark(Base):
    __tablename__ = "work_order_remarks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(String(50), ForeignKey("work_orders.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(String(20), nullable=False)

    creator = relationship("User", foreign_keys=[created_by])
