import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. 检查并添加 priority 到 work_orders
    cursor.execute("PRAGMA table_info(work_orders)")
    cols = [row[1] for row in cursor.fetchall()]
    if 'priority' not in cols:
        print("[1/2] 添加 priority 字段到 work_orders 表...")
        cursor.execute("ALTER TABLE work_orders ADD COLUMN priority INTEGER NOT NULL DEFAULT 1")
    else:
        print("[1/2] priority 字段已存在，跳过。")
        
    # 2. 检查并创建 audit_logs
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='audit_logs'")
    if not cursor.fetchone():
        print("[2/2] 创建 audit_logs 表...")
        cursor.execute("""
            CREATE TABLE audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                wo_id TEXT,
                action TEXT NOT NULL,
                details TEXT,
                created_by INTEGER REFERENCES users(id),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("CREATE INDEX ix_audit_logs_wo_id ON audit_logs(wo_id)")
    else:
        print("[2/2] audit_logs 表已存在，跳过。")

    conn.commit()
    conn.close()
    print("✅ 数据库结构升级完成。")

if __name__ == '__main__':
    migrate()
