"""
迁移脚本: 为 projects 表添加字段
  - machines_per_chamber  INTEGER  每台温箱可放该项目几台机器

运行方式:
    cd backend
    python migrate_add_machines_per_chamber.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(projects)")
    columns = [row[1] for row in cursor.fetchall()]

    if 'machines_per_chamber' not in columns:
        print("[1/1] 添加 machines_per_chamber 列...")
        cursor.execute("ALTER TABLE projects ADD COLUMN machines_per_chamber INTEGER")
        conn.commit()
        print("  -> 完成")
    else:
        print("[1/1] machines_per_chamber 字段已存在，跳过。")

    print("\n[验证] 当前 projects 表字段:")
    cursor.execute("PRAGMA table_info(projects)")
    cols = [row[1] for row in cursor.fetchall()]
    print(f"  {cols}")

    conn.close()
    print("\n[完成] 迁移结束。")


if __name__ == '__main__':
    migrate()
