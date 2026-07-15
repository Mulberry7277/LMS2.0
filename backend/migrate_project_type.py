import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), '../data/lms.db')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE projects ADD COLUMN project_type VARCHAR(20)")
    print("Added project_type column")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("project_type column already exists")
    else:
        print(f"Error adding project_type: {e}")

conn.commit()
conn.close()
print("Database migration completed successfully")