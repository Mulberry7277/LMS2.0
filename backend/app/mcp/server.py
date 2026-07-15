from fastmcp import FastMCP
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.project import Project, ProductModel
from app.models.chamber import Chamber
from app.models.work_order import WorkOrder
from datetime import datetime
import random
from typing import List, Optional
import json

# Create MCP server
mcp = FastMCP("LabManagementSystem")

# --- Projects Tools ---

@mcp.tool()
def list_projects(skip: int = 0, limit: int = 100) -> str:
    """List all projects."""
    db = SessionLocal()
    try:
        projects = db.query(Project).offset(skip).limit(limit).all()
        result = []
        for p in projects:
            result.append({
                "id": p.id,
                "project_code": p.project_code,
                "project_type": p.project_type,
                "project_status": p.project_status,
                "platform_name": p.platform_name
            })
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error listing projects: {str(e)}"
    finally:
        db.close()

@mcp.tool()
def get_project(project_id: int) -> str:
    """Get details of a specific project by its ID."""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return f"Project with ID {project_id} not found."
        
        project_data = {
            "id": project.id,
            "project_code": project.project_code,
            "project_type": project.project_type,
            "project_status": project.project_status,
            "platform_name": project.platform_name,
            "supported_memory_types": project.supported_memory_types,
            "memory_slots": project.memory_slots,
            "machine_count": project.machine_count,
            "product_models": [
                {
                    "product_code": pm.product_code,
                    "product_name": pm.product_name,
                    "cpu_model": pm.cpu_model
                } for pm in project.product_models
            ]
        }
        return json.dumps(project_data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error getting project: {str(e)}"
    finally:
        db.close()

@mcp.tool()
def create_project(
    project_code: str,
    project_type: Optional[str] = None,
    project_status: str = "Active",
    platform_name: Optional[str] = None
) -> str:
    """Create a new project."""
    db = SessionLocal()
    try:
        existing = db.query(Project).filter(Project.project_code == project_code).first()
        if existing:
            return f"Error: Project with code {project_code} already exists."
        
        new_project = Project(
            project_code=project_code,
            project_type=project_type,
            project_status=project_status,
            platform_name=platform_name
        )
        db.add(new_project)
        db.commit()
        db.refresh(new_project)
        return f"Project created successfully with ID: {new_project.id}"
    except Exception as e:
        db.rollback()
        return f"Error creating project: {str(e)}"
    finally:
        db.close()

@mcp.tool()
def update_project(
    project_id: int,
    project_code: Optional[str] = None,
    project_status: Optional[str] = None,
    platform_name: Optional[str] = None
) -> str:
    """Update an existing project."""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return f"Error: Project with ID {project_id} not found."
        
        if project_code:
            project.project_code = project_code
        if project_status:
            project.project_status = project_status
        if platform_name:
            project.platform_name = platform_name
            
        db.commit()
        return f"Project with ID {project_id} updated successfully."
    except Exception as e:
        db.rollback()
        return f"Error updating project: {str(e)}"
    finally:
        db.close()

@mcp.tool()
def delete_project(project_id: int) -> str:
    """Delete a project."""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return f"Error: Project with ID {project_id} not found."
        
        db.delete(project)
        db.commit()
        return f"Project with ID {project_id} deleted successfully."
    except Exception as e:
        db.rollback()
        return f"Error deleting project: {str(e)}"
    finally:
        db.close()

# --- Chambers Tools ---

@mcp.tool()
def list_chambers() -> str:
    """List all chambers/equipment."""
    db = SessionLocal()
    try:
        chambers = db.query(Chamber).all()
        result = [
            {
                "id": c.id,
                "name": c.name,
                "total_slots": c.total_slots,
                "status": c.status
            } for c in chambers
        ]
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error listing chambers: {str(e)}"
    finally:
        db.close()

@mcp.tool()
def create_chamber(name: str, total_slots: int = 1, status: str = "active") -> str:
    """Create a new chamber."""
    db = SessionLocal()
    try:
        new_chamber = Chamber(name=name, total_slots=total_slots, status=status)
        db.add(new_chamber)
        db.commit()
        db.refresh(new_chamber)
        return f"Chamber created successfully with ID: {new_chamber.id}"
    except Exception as e:
        db.rollback()
        return f"Error creating chamber: {str(e)}"
    finally:
        db.close()

# --- Work Orders Tools ---

def generate_wo_id(db: Session) -> str:
    from app.models.system_sequence import SystemSequence
    now = datetime.now()
    year_str = now.strftime("%y")
    seq_name = f"WO_{year_str}"
    
    seq = db.query(SystemSequence).filter(SystemSequence.name == seq_name).with_for_update().first()
    if not seq:
        seq = SystemSequence(name=seq_name, current_value=0)
        db.add(seq)
        db.flush()
    
    seq.current_value += 1
    db.flush()
    
    seq_val_str = f"{seq.current_value:03d}"
    return f"WO{year_str}-{seq_val_str}"

@mcp.tool()
def list_work_orders(status: Optional[str] = None, skip: int = 0, limit: int = 100) -> str:
    """List all test work orders, optionally filtered by status."""
    db = SessionLocal()
    try:
        query = db.query(WorkOrder)
        if status:
            query = query.filter(WorkOrder.status == status)
        work_orders = query.offset(skip).limit(limit).all()
        result = []
        for wo in work_orders:
            result.append({
                "id": wo.id,
                "project_id": wo.project_id,
                "project_code": wo.project.project_code if wo.project else None,
                "pn_id": wo.pn_id,
                "status": wo.status,
                "sample_count": wo.sample_count,
                "estimated_date": wo.estimated_date
            })
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Error listing work orders: {str(e)}"
    finally:
        db.close()

@mcp.tool()
def create_work_order(
    project_id: int,
    pn_id: int,
    sample_count: int = 1,
    chamber_count: int = 1,
    machine_count: int = 1,
    created_by_user_id: int = 1
) -> str:
    """Create a new test work order (AI down-sampling/issuing work orders)."""
    db = SessionLocal()
    try:
        new_wo = WorkOrder(
            id=generate_wo_id(db),
            project_id=project_id,
            pn_id=pn_id,
            sample_count=sample_count,
            chamber_count=chamber_count,
            machine_count=machine_count,
            created_by=created_by_user_id,
            status="Planning"
        )
        db.add(new_wo)
        db.commit()
        db.refresh(new_wo)
        return f"Work order created successfully with ID: {new_wo.id}"
    except Exception as e:
        db.rollback()
        return f"Error creating work order: {str(e)}"
    finally:
        db.close()

@mcp.tool()
def update_work_order_status(wo_id: str, status: str, rejection_reason: Optional[str] = None) -> str:
    """Update the status of a work order (e.g., to 'In_Progress', 'Completed', 'Rejected')."""
    db = SessionLocal()
    try:
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo:
            return f"Error: Work Order with ID {wo_id} not found."
        
        wo.status = status
        if rejection_reason:
            wo.rejection_reason = rejection_reason
            
        db.commit()
        return f"Work Order {wo_id} status updated to {status}."
    except Exception as e:
        db.rollback()
        return f"Error updating work order: {str(e)}"
    finally:
        db.close()

if __name__ == "__main__":
    mcp.run()
