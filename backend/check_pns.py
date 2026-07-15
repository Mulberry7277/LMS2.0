from app.core.database import SessionLocal
from app.models.product_pn import ProductPN

db = SessionLocal()
try:
    total = db.query(ProductPN).count()
    print(f'Total ProductPNs: {total}')
    
    # 获取前20条记录
    pns = db.query(ProductPN).limit(20).all()
    print(f'First 20 ProductPNs:')
    for pn in pns:
        print(f'  ID: {pn.id}, PN: {pn.pn_code}')
finally:
    db.close()
