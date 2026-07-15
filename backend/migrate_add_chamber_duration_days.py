"""
迁移脚本: 为 work_orders 表添加字段
  - chamber_duration_days  INTEGER  温箱测试时长（天）

运行方式:
    cd backend
    python migrate_add_chamber_duration_days.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(work_orders)")
    columns = [row[1] for row in cursor.fetchall()]

    if 'chamber_duration_days' not in columns:
        print("[1/1] 添加 chamber_duration_days 列...")
        cursor.execute("ALTER TABLE work_orders ADD COLUMN chamber_duration_days INTEGER")
        conn.commit()
        print("  -> 完成")
    else:
        print("[1/1] chamber_duration_days 字段已存在，跳过。")

    print("\n[验证] 当前 work_orders 表字段:")
    cursor.execute("PRAGMA table_info(work_orders)")
    cols = [row[1] for row in cursor.fetchall()]
    print(f"  {cols}")

    conn.close()
    print("\n[完成] 迁移结束。")


if __name__ == '__main__':
    migrate()
