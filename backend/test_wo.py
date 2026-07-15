import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app.core.database import SessionLocal
from app.api.work_orders import get_work_order
from app.models.user import User

db = SessionLocal()
class FakeUser:
    id = 1
    role = "SA"

wo = get_work_order("WO-20260424-203356354-31560", db, FakeUser())
print(wo.model_dump_json(indent=2))
