from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
import pandas as pd
import io
from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.schemas.product_pn import ProductPNCreate, ProductPNResponse, ProductPNBatchImport, ProductPNListResponse
from app.models.product_pn import ProductPN
from app.models.work_order import WorkOrder
from app.models.user import User

router = APIRouter(prefix="/product-pns", tags=["Product PNs"])


@router.post("", response_model=ProductPNResponse)
def create_product_pn(
    pn_data: ProductPNCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    existing_pn = db.query(ProductPN).filter(ProductPN.pn_code == pn_data.pn_code).first()
    if existing_pn:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="PN code already exists"
        )
    
    new_pn = ProductPN(**pn_data.model_dump())
    db.add(new_pn)
    db.commit()
    db.refresh(new_pn)
    return new_pn


@router.get("", response_model=ProductPNListResponse)
def list_product_pns(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(ProductPN)
    
    # 如果提供了搜索参数，在多个字段中搜索
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                ProductPN.pn_code.ilike(search_pattern),
                ProductPN.fru.ilike(search_pattern),
                ProductPN.memory_type.ilike(search_pattern),
                ProductPN.capacity.ilike(search_pattern),
                ProductPN.generation.ilike(search_pattern),
                ProductPN.frequency.ilike(search_pattern),
                ProductPN.name.ilike(search_pattern),
                ProductPN.supplier.ilike(search_pattern),
                ProductPN.supplier_part_number.ilike(search_pattern),
                ProductPN.die_wafer_tech_package.ilike(search_pattern),
                ProductPN.category.ilike(search_pattern)
            )
        )
    
    # 获取总数（在分页之前）
    total = query.count()
    
    # 获取分页数据
    data = query.offset(skip).limit(limit).all()
    
    return ProductPNListResponse(data=data, total=total)


@router.get("/{pn_id}/usage", response_model=dict)
def get_pn_usage(
    pn_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """检查PN是否被工单引用"""
    pn = db.query(ProductPN).filter(ProductPN.id == pn_id).first()
    if not pn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product PN not found"
        )
    
    work_orders = db.query(WorkOrder).filter(WorkOrder.pn_id == pn_id).all()
    
    return {
        'is_used': len(work_orders) > 0,
        'work_order_count': len(work_orders),
        'work_orders': [
            {
                'id': wo.id,
                'status': wo.status
            } for wo in work_orders
        ]
    }


@router.get("/{pn_id}", response_model=ProductPNResponse)
def get_product_pn(
    pn_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    pn = db.query(ProductPN).filter(ProductPN.id == pn_id).first()
    if not pn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product PN not found"
        )
    return pn


@router.put("/{pn_id}", response_model=ProductPNResponse)
def update_product_pn(
    pn_id: int,
    pn_data: ProductPNCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    pn = db.query(ProductPN).filter(ProductPN.id == pn_id).first()
    if not pn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product PN not found"
        )
    
    for field, value in pn_data.model_dump(exclude_unset=True).items():
        setattr(pn, field, value)
    
    db.commit()
    db.refresh(pn)
    return pn


@router.delete("/{pn_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product_pn(
    pn_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    pn = db.query(ProductPN).filter(ProductPN.id == pn_id).first()
    if not pn:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product PN not found"
        )
    
    # 检查是否有工单引用该PN
    work_orders = db.query(WorkOrder).filter(WorkOrder.pn_id == pn_id).all()
    if work_orders:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete PN because it is referenced by {len(work_orders)} work order(s)"
        )
    
    db.delete(pn)
    db.commit()
    return None


@router.post("/import", response_model=dict)
async def import_product_pns(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    """从Excel文件导入产品PN数据（支持 .xlsx / .xls）"""
    if not (file.filename.endswith('.xlsx') or file.filename.endswith('.xls')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 Excel 文件（.xlsx 或 .xls）"
        )

    try:
        contents = await file.read()
        engine = 'openpyxl' if file.filename.endswith('.xlsx') else 'xlrd'
        df = pd.read_excel(io.BytesIO(contents), engine=engine)

        # 去除列名首尾空白，防止隐含空格导致匹配失败
        df.columns = df.columns.str.strip()

        # 检查必需列
        if 'Lenovo PN' not in df.columns:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Excel 文件缺少必需列 'Lenovo PN'，请使用系统导出的模板"
            )

        # 列名映射（与导出完全一致）
        column_mapping = {
            'Lenovo PN': 'pn_code',
            'FRU': 'fru',
            'Memory Type': 'memory_type',
            'Capacity': 'capacity',
            'Generation': 'generation',
            'Frequency': 'frequency',
            'Name': 'name',
            'Supplier': 'supplier',
            'Supplier Part Number': 'supplier_part_number',
            'Die /wafer tech/Package': 'die_wafer_tech_package'
        }
        df = df.rename(columns=column_mapping)

        def clean(val):
            """将 NaN / 空字符串统一转为 None"""
            if val is None or (isinstance(val, float) and pd.isna(val)):
                return None
            s = str(val).strip()
            return s if s and s.lower() != 'nan' else None

        imported_count = 0
        skipped_count = 0
        updated_count = 0

        for _, row in df.iterrows():
            pn_code = clean(row.get('pn_code'))
            if not pn_code:
                continue

            existing_pn = db.query(ProductPN).filter(ProductPN.pn_code == pn_code).first()
            if existing_pn:
                skipped_count += 1
                continue

            new_pn = ProductPN(
                pn_code=pn_code,
                fru=clean(row.get('fru')),
                memory_type=clean(row.get('memory_type')),
                capacity=clean(row.get('capacity')),
                generation=clean(row.get('generation')),
                frequency=clean(row.get('frequency')),
                name=clean(row.get('name')),
                supplier=clean(row.get('supplier')),
                supplier_part_number=clean(row.get('supplier_part_number')),
                die_wafer_tech_package=clean(row.get('die_wafer_tech_package')),
                category='Memory'
            )
            db.add(new_pn)
            imported_count += 1

        db.commit()

        return {
            'message': f'导入完成：新增 {imported_count} 条，跳过已有 {skipped_count} 条',
            'imported': imported_count,
            'skipped': skipped_count
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导入失败：{str(e)}"
        )
