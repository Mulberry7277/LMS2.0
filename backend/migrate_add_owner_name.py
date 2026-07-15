"""
迁移脚本: 为 projects 表添加 owner_name 字段（自由文本）

运行方式:
    cd backend
    python migrate_add_owner_name.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(projects)")
    columns = [row[1] for row in cursor.fetchall()]

    if 'owner_name' in columns:
        print("[OK] owner_name 字段已存在，无需迁移。")
        conn.close()
        return

    print("[1/2] 添加 owner_name 列...")
    cursor.execute("ALTER TABLE projects ADD COLUMN owner_name TEXT")
    conn.commit()
    print("  -> 完成")

    print("[2/2] 验证...")
    cursor.execute("PRAGMA table_info(projects)")
    cols = [row[1] for row in cursor.fetchall()]
    print(f"  当前字段: {cols}")

    conn.close()
    print("\n[完成] 迁移成功！")

if __name__ == '__main__':
    migrate()
