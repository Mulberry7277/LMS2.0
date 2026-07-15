import sys
import os
from sqlalchemy import create_engine

# Add the project root to python path to allow importing app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import Base
from app.models.sut import SUT
from app.models.test_item import TestItem
from app.models.test_execution import TestExecution, TestExecutionLog

DATABASE_URL = "sqlite:///../data/lms.db" # Wait, the script will run from backend directory, lms.db is in ../data/lms.db

def upgrade():
    engine = create_engine(DATABASE_URL)
    SUT.__table__.create(engine, checkfirst=True)
    TestItem.__table__.create(engine, checkfirst=True)
    TestExecution.__table__.create(engine, checkfirst=True)
    TestExecutionLog.__table__.create(engine, checkfirst=True)
    print("Migration successful: Added SUT, TestItem, TestExecution, and TestExecutionLog tables.")

if __name__ == "__main__":
    upgrade()
