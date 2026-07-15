import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, Base
from app.models.work_order_remark import WorkOrderRemark

print("Creating work_order_remarks table...")
Base.metadata.create_all(bind=engine)
print("Table created successfully!")
