from app.core.database import SessionLocal
from app.models.product_pn import ProductPN

db = SessionLocal()
try:
    pn = db.query(ProductPN).first()
    if pn:
        print(f"First PN: ID={pn.id}, PN Code={pn.pn_code}")
        
        # 检查是否有外键约束
        try:
            db.delete(pn)
            db.commit()
            print("Delete successful")
        except Exception as e:
            print(f"Delete failed: {e}")
            db.rollback()
    else:
        print("No PN found")
finally:
    db.close()
