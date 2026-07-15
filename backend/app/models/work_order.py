from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id = Column(String(50), primary_key=True)
    pn_id = Column(Integer, ForeignKey("product_pns.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    chamber_count = Column(Integer, nullable=False, default=1)
    sample_count = Column(Integer, nullable=False, default=1)
    machine_count = Column(Integer, nullable=False, default=1)
    priority = Column(Integer, nullable=False, default=1)   # 1=Normal, 2=High, 3=Urgent
    status = Column(String(20), nullable=False, default="Planning")
    target_date = Column(String(25), nullable=True)
    start_date = Column(String(25), nullable=True)
    end_date = Column(String(25), nullable=True)
    estimated_date = Column(String(25), nullable=True)
    report_url = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    rejection_reason = Column(Text, nullable=True)
    chamber_duration_days = Column(Integer, nullable=True)  # 温箱测试时长（天）
    actual_start_date = Column(String(25), nullable=True)   # 实际开始时间（测试员认领时填写）
    actual_end_date   = Column(String(25), nullable=True)   # 实际结束时间（测试员提交报告时填写）
    created_at = Column(String(20), nullable=True)  # 格式: YYYY-MM-DD HH:MM
    remark = Column(Text, nullable=True)
    remark_updated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    remark_updated_at = Column(String(25), nullable=True)
    
    pn = relationship("ProductPN", backref="work_orders")
    project = relationship("Project", backref="work_orders")
    creator = relationship("User", foreign_keys=[created_by], backref="created_work_orders")
    assignee = relationship("User", foreign_keys=[assignee_id], backref="assigned_work_orders")
    remark_updater = relationship("User", foreign_keys=[remark_updated_by])
    
    remarks = relationship("WorkOrderRemark", backref="work_order", cascade="all, delete-orphan", order_by="WorkOrderRemark.created_at.desc()")
