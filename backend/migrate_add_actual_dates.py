"""
迁移脚本: 为 work_orders 表添加实际日期字段

  - actual_start_date  TEXT  实际开始时间（测试员认领时填写）
  - actual_end_date    TEXT  实际结束时间（测试员提交报告时填写）

运行方式:
    cd backend
    python migrate_add_actual_dates.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(work_orders)")
    columns = [row[1] for row in cursor.fetchall()]

    added = []

    if 'actual_start_date' not in columns:
        print("[1/2] 添加 actual_start_date 列...")
        cursor.execute("ALTER TABLE work_orders ADD COLUMN actual_start_date TEXT")
        conn.commit()
        print("  -> 完成")
        added.append('actual_start_date')
    else:
        print("[1/2] actual_start_date 已存在，跳过。")

    if 'actual_end_date' not in columns:
        print("[2/2] 添加 actual_end_date 列...")
        cursor.execute("ALTER TABLE work_orders ADD COLUMN actual_end_date TEXT")
        conn.commit()
        print("  -> 完成")
        added.append('actual_end_date')
    else:
        print("[2/2] actual_end_date 已存在，跳过。")

    print("\n[验证] 当前 work_orders 表字段:")
    cursor.execute("PRAGMA table_info(work_orders)")
    cols = [row[1] for row in cursor.fetchall()]
    print(f"  {cols}")

    conn.close()
    if added:
        print(f"\n[完成] 成功添加字段: {added}")
    else:
        print("\n[完成] 所有字段已存在，无需迁移。")


if __name__ == '__main__':
    migrate()
