from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
import random
import string
from datetime import datetime
from app.core.database import get_db
from app.core.deps import require_role, get_current_user
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.models.project import Project, ProductModel
from app.models.user import User
from app.models.work_order import WorkOrder

router = APIRouter(prefix="/projects", tags=["Projects"])


def _generate_proj_id(db: Session, length: int = 5) -> str:
    """生成唯一的 proj_id（大写字母+数字）"""
    chars = string.ascii_uppercase + string.digits
    for _ in range(100):
        candidate = ''.join(random.choices(chars, k=length))
        if not db.query(Project).filter(Project.proj_id == candidate).first():
            return candidate
    raise ValueError("无法生成唯一的 Project ID，请手动输入")


def _project_response(project: Project) -> dict:
    """把 ORM Project 对象转成 dict，供 Pydantic 校验。"""
    return {
        "id": project.id,
        "project_code": project.project_code,
        "project_type": project.project_type,
        "project_status": project.project_status,
        "platform_name": project.platform_name,
        "supported_memory_types": project.supported_memory_types,
        "memory_slots": project.memory_slots,
        "machine_count": project.machine_count,
        "test_cycle_days": project.test_cycle_days,
        "machines_per_chamber": project.machines_per_chamber,
        "owner_name": project.owner_name,
        "owner_id": project.owner_id,
        "created_at": project.created_at,
        "project_year": project.project_year,
        "proj_id": project.proj_id,
        "product_models": [
            {
                "id": pm.id,
                "project_id": pm.project_id,
                "product_code": pm.product_code,
                "product_name": pm.product_name,
                "platform_name": pm.platform_name,
                "cpu_model": pm.cpu_model,
                "bios_version": pm.bios_version,
            }
            for pm in project.product_models
        ],
    }


@router.post("", response_model=ProjectResponse)
def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    existing_project = db.query(Project).filter(Project.project_code == project_data.project_code).first()
    if existing_project:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Project code already exists"
        )

    # 校验 proj_id 唯一性（若手动输入）
    if project_data.proj_id:
        if len(project_data.proj_id) > 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project ID 不得超过5个字符"
            )
        if db.query(Project).filter(Project.proj_id == project_data.proj_id).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project ID 已存在，请使用其他值"
            )

    project_dict = project_data.model_dump(exclude={"product_models"})
    # 自动设置创建时间
    project_dict["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    # 若未提供 proj_id，自动生成
    if not project_dict.get("proj_id"):
        project_dict["proj_id"] = _generate_proj_id(db)
    new_project = Project(**project_dict)
    
    db.add(new_project)
    db.commit()

    for pm_data in project_data.product_models:
        pm = ProductModel(**pm_data.model_dump(), project_id=new_project.id)
        db.add(pm)

    db.commit()
    db.refresh(new_project)
    return _project_response(new_project)


@router.get("", response_model=List[ProjectResponse])
def list_projects(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    projects = db.query(Project).offset(skip).limit(limit).all()
    return [_project_response(p) for p in projects]


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    return _project_response(project)


@router.get("/{project_id}/usage")
def get_project_usage(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="项目不存在"
        )
    
    work_orders = db.query(WorkOrder).filter(WorkOrder.project_id == project_id).all()
    
    return {
        "is_used": len(work_orders) > 0,
        "work_order_count": len(work_orders),
        "work_orders": [
            {
                "id": wo.id,
                "status": wo.status
            }
            for wo in work_orders
        ]
    }


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # 检查项目代号是否与其他项目重复
    if project_data.project_code != project.project_code:
        existing_project = db.query(Project).filter(Project.project_code == project_data.project_code).first()
        if existing_project:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project code already exists"
            )

    # 校验 proj_id 唯一性（若修改了 proj_id）
    if project_data.proj_id and project_data.proj_id != project.proj_id:
        if len(project_data.proj_id) > 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project ID 不得超过5个字符"
            )
        if db.query(Project).filter(Project.proj_id == project_data.proj_id).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Project ID 已存在，请使用其他值"
            )

    project_dict = project_data.model_dump(exclude={"product_models"})
    # 保留原始创建时间，不允许被修改
    project_dict.pop("created_at", None)
    for key, value in project_dict.items():
        setattr(project, key, value)

    # 重置产品型号: 简化的处理，先删除所有现有型号，然后插入新的
    db.query(ProductModel).filter(ProductModel.project_id == project_id).delete()
    
    for pm_data in project_data.product_models:
        pm = ProductModel(**pm_data.model_dump(), project_id=project_id)
        db.add(pm)
    
    db.commit()
    db.refresh(project)
    return _project_response(project)


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="项目不存在"
        )
    
    work_orders = db.query(WorkOrder).filter(WorkOrder.project_id == project_id).all()
    if work_orders:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无法删除项目'{project.project_code}'，该项目正在被{len(work_orders)}个工单使用"
        )
    
    db.delete(project)
    db.commit()
    return {"message": "项目删除成功"}


@router.post("/import")
async def import_projects(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    """从Excel文件导入项目数据（支持 .xlsx / .xls），同时导入测试机台子数据"""
    if not (file.filename.endswith('.xlsx') or file.filename.endswith('.xls')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 Excel 文件（.xlsx 或 .xls）"
        )

    try:
        import io as _io
        contents = await file.read()
        engine = 'openpyxl' if file.filename.endswith('.xlsx') else 'xlrd'
        df = pd.read_excel(_io.BytesIO(contents), engine=engine)

        # 去除列名空白
        df.columns = df.columns.str.strip()

        if 'Project Code' not in df.columns:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Excel file is missing required column 'Project Code'. Please use the template exported from this system."
            )

        def clean_str(val):
            if val is None or (isinstance(val, float) and pd.isna(val)):
                return None
            s = str(val).strip()
            return s if s and s.lower() != 'nan' else None

        def clean_int(val):
            try:
                if val is None or (isinstance(val, float) and pd.isna(val)):
                    return None
                return int(val)
            except (ValueError, TypeError):
                return None

        success_count = 0
        skip_count = 0
        error_count = 0
        errors = []

        # Group by Project Code — one project may span multiple rows (one per machine)
        grouped = df.groupby('Project Code', sort=False)

        for project_code_raw, group in grouped:
            project_code = clean_str(project_code_raw)
            if not project_code:
                continue

            try:
                existing = db.query(Project).filter(Project.project_code == project_code).first()
                if existing:
                    skip_count += 1
                    errors.append(f"Project '{project_code}' already exists, skipped")
                    continue

                first_row = group.iloc[0]

                # 处理 proj_id：若 Excel 有值则用，否则自动生成；唯一性校验
                raw_proj_id = clean_str(first_row.get('Project ID'))
                if raw_proj_id:
                    raw_proj_id = raw_proj_id[:5]  # 截断超长值
                    if db.query(Project).filter(Project.proj_id == raw_proj_id).first():
                        raw_proj_id = _generate_proj_id(db)
                else:
                    raw_proj_id = _generate_proj_id(db)

                new_project = Project(
                    project_code=project_code,
                    project_type=clean_str(first_row.get('Project Type')),
                    project_status=clean_str(first_row.get('Project Status')) or 'Active',
                    platform_name=clean_str(first_row.get('Platform')),
                    supported_memory_types=clean_str(first_row.get('Supported Memory Types')),
                    memory_slots=clean_int(first_row.get('Memory Slots')),
                    machine_count=clean_int(first_row.get('Machine Count')),
                    test_cycle_days=clean_int(first_row.get('Test Cycle Days')),
                    machines_per_chamber=clean_int(first_row.get('Machines Per Chamber')),
                    owner_name=clean_str(first_row.get('Owner')),
                    project_year=clean_int(first_row.get('Project Year')),
                    proj_id=raw_proj_id,
                    created_at=clean_str(first_row.get('Created At')) or datetime.now().strftime("%Y-%m-%d %H:%M"),
                )
                db.add(new_project)
                db.flush()  # get new_project.id

                # Import machine rows
                for _, row in group.iterrows():
                    machine_sn = clean_str(row.get('Machine SN'))
                    product_name = clean_str(row.get('Product Name'))
                    if not machine_sn and not product_name:
                        continue  # skip empty rows
                    model = ProductModel(
                        project_id=new_project.id,
                        product_code=machine_sn,
                        product_name=product_name,
                        platform_name=None,  # platform is inherited from project
                        cpu_model=clean_str(row.get('CPU Model')),
                        bios_version=clean_str(row.get('BIOS Version'))
                    )
                    db.add(model)

                db.commit()
                success_count += 1

            except Exception as e:
                db.rollback()
                error_count += 1
                errors.append(f"Project '{project_code}' import failed: {str(e)}")

        return {
            "message": f"Import complete: {success_count} imported, {skip_count} skipped, {error_count} failed",
            "success_count": success_count,
            "skip_count": skip_count,
            "error_count": error_count,
            "errors": errors
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Import failed: {str(e)}"
        )


@router.get("/generate-proj-id")
def generate_proj_id(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    """生成一个唯一的 Project ID（5位大写字母+数字）"""
    try:
        proj_id = _generate_proj_id(db)
        return {"proj_id": proj_id}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/{project_id}/clone", response_model=ProjectResponse)
def clone_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("SA", "LA"))
):
    """复制一个项目，包括其所有测试机台（产品型号）记录"""
    original = db.query(Project).filter(Project.id == project_id).first()
    if not original:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="项目不存在"
        )

    # 生成不冲突的新项目代号
    base_code = original.project_code
    new_code = f"{base_code}_copy"
    suffix = 1
    while db.query(Project).filter(Project.project_code == new_code).first():
        suffix += 1
        new_code = f"{base_code}_copy{suffix}"

    new_project = Project(
        project_code=new_code,
        project_type=original.project_type,
        project_status=original.project_status,
        platform_name=original.platform_name,
        supported_memory_types=original.supported_memory_types,
        memory_slots=original.memory_slots,
        machine_count=original.machine_count,
        machines_per_chamber=original.machines_per_chamber,
        owner_id=original.owner_id,
    )
    db.add(new_project)
    db.commit()

    # 复制测试机台（产品型号）列表
    for pm in original.product_models:
        new_pm = ProductModel(
            project_id=new_project.id,
            product_code=pm.product_code,
            product_name=pm.product_name,
            platform_name=pm.platform_name,
            cpu_model=pm.cpu_model,
            bios_version=pm.bios_version,
        )
        db.add(new_pm)

    db.commit()
    db.refresh(new_project)
    return _project_response(new_project)
