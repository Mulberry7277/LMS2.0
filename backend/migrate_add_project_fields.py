"""
迁移脚本: 为 projects 表添加以下字段
  - created_at   TEXT(20)    项目创建时间，格式 YYYY-MM-DD HH:MM
  - project_year INTEGER     项目年份
  - proj_id      TEXT(5)     项目唯一标识，1-5位字符串，UNIQUE

运行方式:
    cd backend
    python migrate_add_project_fields.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(projects)")
    columns = [row[1] for row in cursor.fetchall()]

    added = []

    if 'created_at' not in columns:
        print("[1/3] 添加 created_at 列...")
        cursor.execute("ALTER TABLE projects ADD COLUMN created_at TEXT")
        conn.commit()
        print("  -> 完成")
        added.append('created_at')
    else:
        print("[1/3] created_at 字段已存在，跳过。")

    if 'project_year' not in columns:
        print("[2/3] 添加 project_year 列...")
        cursor.execute("ALTER TABLE projects ADD COLUMN project_year INTEGER")
        conn.commit()
        print("  -> 完成")
        added.append('project_year')
    else:
        print("[2/3] project_year 字段已存在，跳过。")

    if 'proj_id' not in columns:
        print("[3/3] 添加 proj_id 列...")
        cursor.execute("ALTER TABLE projects ADD COLUMN proj_id TEXT")
        conn.commit()
        # SQLite does not support adding UNIQUE constraint via ALTER TABLE directly,
        # but the application enforces uniqueness at the API level.
        # To enforce at DB level, create a unique index.
        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_projects_proj_id ON projects(proj_id) WHERE proj_id IS NOT NULL")
        conn.commit()
        print("  -> 完成（已创建 UNIQUE 索引）")
        added.append('proj_id')
    else:
        print("[3/3] proj_id 字段已存在，跳过。")

    print("\n[验证] 当前 projects 表字段:")
    cursor.execute("PRAGMA table_info(projects)")
    cols = [row[1] for row in cursor.fetchall()]
    print(f"  {cols}")

    conn.close()

    if added:
        print(f"\n[完成] 成功添加字段: {added}")
    else:
        print("\n[完成] 所有字段已存在，无需迁移。")


if __name__ == '__main__':
    migrate()
