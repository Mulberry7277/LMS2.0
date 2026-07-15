from sqlalchemy import Column, Integer, String, Text
from app.core.database import Base

class TestItem(Base):
    __tablename__ = "test_items"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False) # 测试名称
    command = Column(Text, nullable=False) # 执行的具体指令或脚本
    description = Column(String(255), nullable=True)
    estimated_minutes = Column(Integer, nullable=True, default=0) # 预估执行时间
