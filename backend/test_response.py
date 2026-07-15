from app.core.database import SessionLocal
from app.models.product_pn import ProductPN
from app.schemas.product_pn import ProductPNListResponse

db = SessionLocal()
try:
    query = db.query(ProductPN)
    total = query.count()
    data = query.offset(0).limit(20).all()
    
    response = ProductPNListResponse(data=data, total=total)
    print(f'Total: {response.total}')
    print(f'Data count: {len(response.data)}')
    print(f'First item: {response.data[0] if response.data else "No data"}')
    
    # 检查序列化
    import json
    from pydantic.json import pydantic_encoder
    response_dict = response.model_dump()
    print(f'Response dict keys: {response_dict.keys()}')
    print(f'Response dict total: {response_dict.get("total")}')
    print(f'Response dict data length: {len(response_dict.get("data", []))}')
finally:
    db.close()
