"""
回填脚本: 为 projects 表中 created_at 为空的记录补填创建时间

策略：
  - 优先从最早的关联 WorkOrder 的 created_at 推断
  - 若无关联 WO，则用当前时间作为兜底

运行方式:
    cd backend
    python migrate_backfill_project_created_at.py
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')

def migrate():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 检查 created_at 列是否存在
    cursor.execute("PRAGMA table_info(projects)")
    cols = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in cols:
        print("[错误] projects 表中没有 created_at 列，请先运行 migrate_add_project_fields.py")
        conn.close()
        return

    # 查找所有 created_at 为空的项目
    cursor.execute("SELECT id, project_code FROM projects WHERE created_at IS NULL OR created_at = ''")
    projects = cursor.fetchall()

    if not projects:
        print("[完成] 所有项目都已有 created_at，无需回填。")
        conn.close()
        return

    print(f"[信息] 找到 {len(projects)} 个需要回填的项目")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    updated = 0

    for proj in projects:
        proj_id = proj['id']
        proj_code = proj['project_code']

        # 尝试从关联的最早 WO 中取 created_at
        fallback = now_str
        try:
            cursor.execute(
                "SELECT created_at FROM work_orders WHERE project_id = ? AND created_at IS NOT NULL ORDER BY created_at ASC LIMIT 1",
                (proj_id,)
            )
            row = cursor.fetchone()
            if row and row[0]:
                fallback = row[0]
        except Exception:
            pass

        cursor.execute(
            "UPDATE projects SET created_at = ? WHERE id = ?",
            (fallback, proj_id)
        )
        print(f"  项目 [{proj_code}] (id={proj_id})  ->  {fallback}")
        updated += 1

    conn.commit()
    conn.close()
    print(f"\n[完成] 成功回填 {updated} 个项目的 created_at")

if __name__ == '__main__':
    migrate()
