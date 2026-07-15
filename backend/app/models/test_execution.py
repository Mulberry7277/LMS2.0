from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class TestExecution(Base):
    __tablename__ = "test_executions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(String(50), ForeignKey("work_orders.id", ondelete="CASCADE"), nullable=False)
    sut_id = Column(Integer, ForeignKey("suts.id"), nullable=False)
    test_item_id = Column(Integer, ForeignKey("test_items.id"), nullable=False)
    status = Column(String(20), nullable=False, default="Pending") # Pending, Running, Passed, Failed, Error
    start_time = Column(String(20), nullable=True) # YYYY-MM-DD HH:MM:SS
    end_time = Column(String(20), nullable=True)
    
    sut = relationship("SUT")
    test_item = relationship("TestItem")

class TestExecutionLog(Base):
    __tablename__ = "test_execution_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    execution_id = Column(Integer, ForeignKey("test_executions.id", ondelete="CASCADE"), nullable=False)
    log_content = Column(Text, nullable=False)
    timestamp = Column(String(20), nullable=False)
    
    execution = relationship("TestExecution", backref="logs")
