from sqlalchemy import Column, Integer, String
from app.core.database import Base


class ProductPN(Base):
    __tablename__ = "product_pns"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    pn_code = Column(String(50), unique=True, nullable=False, index=True)
    fru = Column(String(50), nullable=True)
    memory_type = Column(String(50), nullable=True)
    capacity = Column(String(50), nullable=True)
    generation = Column(String(50), nullable=True)
    frequency = Column(String(50), nullable=True)
    name = Column(String(100), nullable=True)
    supplier = Column(String(100), nullable=True)
    supplier_part_number = Column(String(100), nullable=True)
    die_wafer_tech_package = Column(String(200), nullable=True)
    category = Column(String(50), nullable=True)
