import sys
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models import User, Chamber
from app.models.product_pn import ProductPN
from app.models.project import Project

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    existing_admin = db.query(User).filter(User.username == "admin").first()
    if not existing_admin:
        admin = User(
            username="admin",
            role="SA",
            email="admin@lab.com",
            password_hash=get_password_hash("admin123")
        )
        db.add(admin)
        print("Created admin user (username: admin, password: admin123)")
    
    existing_la = db.query(User).filter(User.username == "labadmin").first()
    if not existing_la:
        la = User(
            username="labadmin",
            role="LA",
            email="labadmin@lab.com",
            password_hash=get_password_hash("labadmin123")
        )
        db.add(la)
        print("Created lab admin user (username: labadmin, password: labadmin123)")
    
    existing_lt = db.query(User).filter(User.username == "tester").first()
    if not existing_lt:
        lt = User(
            username="tester",
            role="LT",
            email="tester@lab.com",
            password_hash=get_password_hash("tester123")
        )
        db.add(lt)
        print("Created lab tester user (username: tester, password: tester123)")
    
    existing_po = db.query(User).filter(User.username == "projectowner").first()
    if not existing_po:
        po = User(
            username="projectowner",
            role="PO",
            email="po@lab.com",
            password_hash=get_password_hash("po123")
        )
        db.add(po)
        print("Created project owner user (username: projectowner, password: po123)")
    
    existing_chamber = db.query(Chamber).filter(Chamber.name == "Chamber-1").first()
    if not existing_chamber:
        chamber = Chamber(name="Chamber-1", total_slots=10, status="active")
        db.add(chamber)
        print("Created chamber: Chamber-1 with 10 slots")
    
    existing_chamber2 = db.query(Chamber).filter(Chamber.name == "Chamber-2").first()
    if not existing_chamber2:
        chamber2 = Chamber(name="Chamber-2", total_slots=8, status="active")
        db.add(chamber2)
        print("Created chamber: Chamber-2 with 8 slots")
    
    existing_pn = db.query(ProductPN).filter(ProductPN.pn_code == "DDR4-3200").first()
    if not existing_pn:
        pn = ProductPN(pn_code="DDR4-3200", category="Memory")
        db.add(pn)
        print("Created product PN: DDR4-3200")
    
    existing_project = db.query(Project).filter(Project.project_code == "Project-Alpha").first()
    if not existing_project:
        project = Project(project_code="Project-Alpha", owner_id=4)
        db.add(project)
        print("Created project: Project-Alpha")
    
    db.commit()
    print("\nDatabase initialization completed successfully!")
    
except Exception as e:
    import traceback
    print(f"\n[错误] 初始化失败: {e}")
    print("详细信息：")
    traceback.print_exc()
    db.rollback()
    db.close()
    sys.exit(1)
finally:
    db.close()
