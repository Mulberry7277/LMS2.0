from sqlalchemy import Column, Integer, String
from app.core.database import Base


class Chamber(Base):
    __tablename__ = "chambers"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    total_slots = Column(Integer, nullable=False, default=1)
    status = Column(String(20), nullable=False, default="active")
