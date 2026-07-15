import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, Base
from app.models.project import Project, ProductModel

def run():
    print("Dropping Project and ProductModel tables...")
    Project.__table__.drop(engine, checkfirst=True)
    ProductModel.__table__.drop(engine, checkfirst=True)
    
    print("Creating tables...")
    Base.metadata.create_all(engine)
    print("Done!")

if __name__ == "__main__":
    run()
