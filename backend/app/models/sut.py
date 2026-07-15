from sqlalchemy import Column, Integer, String
from app.core.database import Base

class SUT(Base):
    __tablename__ = "suts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False) # 机器名称/编号
    ip_address = Column(String(50), nullable=False)
    mac_address = Column(String(50), nullable=True)
    status = Column(String(20), nullable=False, default="Idle") # Idle, Testing, Offline
