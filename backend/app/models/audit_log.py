from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(String(50), index=True, nullable=True) # 可以为空，表示全局重排日志
    action = Column(String(50), nullable=False) # e.g., 'RESCHEDULE', 'STATUS_CHANGE', 'PRIORITY_CHANGE'
    details = Column(Text, nullable=True) # 详细信息，JSON 字符串或纯文本
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True) # 谁触发的，为空表示系统自动
    created_at = Column(DateTime, default=datetime.now)

    user = relationship("User", backref="audit_logs")
