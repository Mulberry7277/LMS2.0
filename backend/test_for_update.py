from app.core.database import SessionLocal
from app.models.system_sequence import SystemSequence
from sqlalchemy.orm import Session

def test():
    db: Session = SessionLocal()
    try:
        seq = db.query(SystemSequence).filter(SystemSequence.name == "WO_test").with_for_update().first()
        if not seq:
            seq = SystemSequence(name="WO_test", current_value=0)
            db.add(seq)
            db.flush()
        seq.current_value += 1
        db.commit()
        print(f"Success! Next value is {seq.current_value}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test()
