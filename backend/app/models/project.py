from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    project_code = Column(String, unique=True, index=True, nullable=False)
    project_type = Column(String, nullable=True)
    project_status = Column(String, nullable=True, default="Active")
    platform_name = Column(String, nullable=True)
    supported_memory_types = Column(String(200), nullable=True)
    memory_slots = Column(Integer, nullable=True)
    machine_count = Column(Integer, nullable=True)
    test_cycle_days = Column(Integer, nullable=True)  # 每个WO的测试周期（天），覆盖项目类型默认值
    machines_per_chamber = Column(Integer, nullable=True)  # 每台温箱可放该项目几台机器
    owner_name = Column(String(100), nullable=True)   # 项目负责人姓名（自由文本）
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(String(20), nullable=True)    # 创建时间 YYYY-MM-DD HH:MM
    project_year = Column(Integer, nullable=True)     # 项目年份
    proj_id = Column(String(5), unique=True, nullable=True)  # 项目ID，1-5位唯一字符串

    owner = relationship("User", backref="projects")
    product_models = relationship("ProductModel", back_populates="project", cascade="all, delete-orphan")


class ProductModel(Base):
    __tablename__ = "product_models"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    product_code = Column(String(100), nullable=True)
    product_name = Column(String(100), nullable=True)
    platform_name = Column(String(100), nullable=True)
    cpu_model = Column(String(100), nullable=True)
    bios_version = Column(String(100), nullable=True)
    
    project = relationship("Project", back_populates="product_models")
