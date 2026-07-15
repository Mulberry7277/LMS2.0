from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.api.work_orders import generate_wo_id

def test_generate_wo_id():
    db: Session = SessionLocal()
    try:
        id1 = generate_wo_id(db)
        print(f"Generated ID 1: {id1}")
        db.commit()
        
        id2 = generate_wo_id(db)
        print(f"Generated ID 2: {id2}")
        db.commit()
        
    finally:
        db.close()

if __name__ == "__main__":
    test_generate_wo_id()
