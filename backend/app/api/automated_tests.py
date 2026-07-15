from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.core.deps import get_db, get_current_user
from app.models.sut import SUT
from app.models.test_item import TestItem
from app.models.test_execution import TestExecution, TestExecutionLog
from app.models.work_order import WorkOrder
from pydantic import BaseModel
from datetime import datetime
import asyncio
from app.core.database import SessionLocal

router = APIRouter()

class ExecutionStart(BaseModel):
    wo_id: str
    sut_id: int
    test_item_ids: List[int]

class ExecutionOut(BaseModel):
    id: int
    wo_id: str
    sut_id: int
    test_item_id: int
    status: str
    start_time: str = None
    end_time: str = None
    
    class Config:
        from_attributes = True

class ExecutionLogOut(BaseModel):
    id: int
    execution_id: int
    log_content: str
    timestamp: str

    class Config:
        from_attributes = True

async def simulated_test_runner(execution_id: int):
    # Use a new session for the background task
    db = SessionLocal()
    try:
        execution = db.query(TestExecution).filter(TestExecution.id == execution_id).first()
        if not execution:
            return
        
        test_item = db.query(TestItem).filter(TestItem.id == execution.test_item_id).first()
        sut = db.query(SUT).filter(SUT.id == execution.sut_id).first()
        
        # Update SUT status
        sut.status = "Testing"
        execution.status = "Running"
        execution.start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db.commit()
        
        # Simulate logs
        logs_to_generate = [
            f"Connecting to SUT {sut.name} ({sut.ip_address})...",
            f"Connection established via simulated router link.",
            f"Executing test command: {test_item.command}",
            f"Running test [{test_item.name}]... Please wait.",
        ]
        
        for i in range(1, 6):
            logs_to_generate.append(f"Progress: {i * 20}%...")
        
        logs_to_generate.append(f"Test '{test_item.name}' completed successfully.")
        
        for log in logs_to_generate:
            await asyncio.sleep(1) # Simulate delay
            new_log = TestExecutionLog(
                execution_id=execution_id,
                log_content=log,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            db.add(new_log)
            db.commit()
            
        # Finalize
        execution.status = "Passed"
        execution.end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sut.status = "Idle"
        db.commit()
                
    except Exception as e:
        execution = db.query(TestExecution).filter(TestExecution.id == execution_id).first()
        if execution:
            execution.status = "Error"
            execution.end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            sut = db.query(SUT).filter(SUT.id == execution.sut_id).first()
            if sut:
                sut.status = "Idle"
                
            new_log = TestExecutionLog(
                execution_id=execution_id,
                log_content=f"ERROR: {str(e)}",
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            db.add(new_log)
            db.commit()
    finally:
        db.close()


@router.post("/execute", response_model=List[ExecutionOut])
def start_execution(data: ExecutionStart, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    # Verify Work Order
    wo = db.query(WorkOrder).filter(WorkOrder.id == data.wo_id).first()
    if not wo:
        raise HTTPException(status_code=404, detail="Work Order not found")
        
    sut = db.query(SUT).filter(SUT.id == data.sut_id).first()
    if not sut:
        raise HTTPException(status_code=404, detail="SUT not found")
    
    if sut.status == "Testing":
        raise HTTPException(status_code=400, detail="SUT is currently testing another job")
        
    executions = []
    for item_id in data.test_item_ids:
        test_item = db.query(TestItem).filter(TestItem.id == item_id).first()
        if not test_item:
            continue
            
        execution = TestExecution(
            wo_id=data.wo_id,
            sut_id=data.sut_id,
            test_item_id=item_id,
            status="Pending"
        )
        db.add(execution)
        db.commit()
        db.refresh(execution)
        executions.append(execution)
        
        # Start background task for simulation
        background_tasks.add_task(simulated_test_runner, execution.id)
        
    return executions

@router.get("/executions/{wo_id}", response_model=List[ExecutionOut])
def get_executions(wo_id: str, db: Session = Depends(get_db)):
    return db.query(TestExecution).filter(TestExecution.wo_id == wo_id).all()

@router.get("/logs/{execution_id}", response_model=List[ExecutionLogOut])
def get_logs(execution_id: int, db: Session = Depends(get_db)):
    return db.query(TestExecutionLog).filter(TestExecutionLog.execution_id == execution_id).order_by(TestExecutionLog.id.asc()).all()
