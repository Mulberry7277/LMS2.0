import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), '../data/lms.db')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE projects ADD COLUMN project_code VARCHAR(50)")
    print("Added project_code column")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("project_code column already exists")
    else:
        print(f"Error adding project_code: {e}")

try:
    cursor.execute("ALTER TABLE projects ADD COLUMN platform_name VARCHAR(100)")
    print("Added platform_name column")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("platform_name column already exists")
    else:
        print(f"Error adding platform_name: {e}")

try:
    cursor.execute("ALTER TABLE projects ADD COLUMN supported_memory_types VARCHAR(200)")
    print("Added supported_memory_types column")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("supported_memory_types column already exists")
    else:
        print(f"Error adding supported_memory_types: {e}")

try:
    cursor.execute("ALTER TABLE projects ADD COLUMN supported_memory_capacities VARCHAR(200)")
    print("Added supported_memory_capacities column")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("supported_memory_capacities column already exists")
    else:
        print(f"Error adding supported_memory_capacities: {e}")

try:
    cursor.execute("ALTER TABLE projects ADD COLUMN memory_slots INTEGER")
    print("Added memory_slots column")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("memory_slots column already exists")
    else:
        print(f"Error adding memory_slots: {e}")

try:
    cursor.execute("ALTER TABLE projects ADD COLUMN machine_count INTEGER")
    print("Added machine_count column")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("machine_count column already exists")
    else:
        print(f"Error adding machine_count: {e}")

conn.commit()
conn.close()
print("Database migration completed successfully")