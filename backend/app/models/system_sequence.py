from sqlalchemy import Column, Integer, String
from app.core.database import Base

class SystemSequence(Base):
    __tablename__ = "system_sequences"

    name = Column(String(50), primary_key=True, index=True)
    current_value = Column(Integer, nullable=False, default=0)
