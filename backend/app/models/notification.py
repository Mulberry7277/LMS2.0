from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(Text, nullable=False)
    related_wo = Column(String(50), nullable=True)
    is_read = Column(Integer, nullable=False, default=0)
    # 通知类型：delay=延期预警，None/''=普通通知
    notification_type = Column(String(50), nullable=True)

    user = relationship("User", backref="notifications")
