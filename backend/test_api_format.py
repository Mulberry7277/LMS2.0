from app.core.database import SessionLocal
from app.models.product_pn import ProductPN
from app.schemas.product_pn import ProductPNListResponse
import json

db = SessionLocal()
try:
    query = db.query(ProductPN)
    total = query.count()
    data = query.offset(0).limit(20).all()
    
    response = ProductPNListResponse(data=data, total=total)
    
    # 检查序列化
    response_dict = response.model_dump()
    print('Response JSON:', json.dumps(response_dict, indent=2, ensure_ascii=False))
    
finally:
    db.close()
