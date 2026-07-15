import sqlite3
import os

def migrate():
    # 假设数据库在 backend/data/lab_management.db，根据其它脚本的位置来找
    db_path = os.path.join(os.path.dirname(__file__), 'data', 'lab_system.db')
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}, trying lab.db...")
        # 看看是不是 lab.db
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'lab.db')

    # 或者使用 DB_URL (如果配置在app.core.config的话)
    from app.core.config import settings
    if "sqlite:///" in settings.DB_URL:
        db_path = settings.DB_URL.replace("sqlite:///", "")

            
    print(f"Using database: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("ALTER TABLE work_orders ADD COLUMN remark TEXT")
        print("Successfully added remark column to work_orders table.")
    except sqlite3.OperationalError as e:
        print(f"Remark column might already exist: {e}")

    try:
        cursor.execute("ALTER TABLE work_orders ADD COLUMN remark_updated_by INTEGER REFERENCES users(id)")
        print("Successfully added remark_updated_by column to work_orders table.")
    except sqlite3.OperationalError as e:
        print(f"Remark_updated_by column might already exist: {e}")

    try:
        cursor.execute("ALTER TABLE work_orders ADD COLUMN remark_updated_at VARCHAR(25)")
        print("Successfully added remark_updated_at column to work_orders table.")
    except sqlite3.OperationalError as e:
        print(f"Remark_updated_at column might already exist: {e}")

    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    migrate()
