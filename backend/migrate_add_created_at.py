"""
迁移脚本: 为 work_orders 表添加 created_at 字段
对已有记录，从 WO 编号中解析日期时间（格式: WO-YYYYMMDD-HHMMSS-XXXX）

运行方式:
    cd backend
    python migrate_add_created_at.py
"""

import sqlite3
import os
import re

# 与 app/core/config.py 保持一致: backend/data/lms.db
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 检查字段是否已存在
    cursor.execute("PRAGMA table_info(work_orders)")
    columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' in columns:
        print("[OK] created_at 字段已存在，无需迁移。")
        conn.close()
        return

    print("[1/3] 添加 created_at 列...")
    cursor.execute("ALTER TABLE work_orders ADD COLUMN created_at TEXT")
    conn.commit()
    print("  -> 完成")

    print("[2/3] 从 WO 编号解析创建时间并回填...")
    cursor.execute("SELECT id FROM work_orders WHERE created_at IS NULL")
    rows = cursor.fetchall()
    updated = 0
    for (wo_id,) in rows:
        # WO-YYYYMMDD-HHMMSS-XXXX
        m = re.match(r'WO-(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})-', wo_id)
        if m:
            yyyy, mm, dd, hh, mi, ss = m.groups()
            created_at = f"{yyyy}-{mm}-{dd} {hh}:{mi}"
            cursor.execute(
                "UPDATE work_orders SET created_at = ? WHERE id = ?",
                (created_at, wo_id)
            )
            updated += 1
        else:
            print(f"  [警告] 无法解析工单号: {wo_id}，跳过")
    conn.commit()
    print(f"  -> 已回填 {updated} 条记录")

    print("[3/3] 验证...")
    cursor.execute("SELECT id, created_at FROM work_orders LIMIT 5")
    for row in cursor.fetchall():
        print(f"  {row[0]} -> {row[1]}")

    conn.close()
    print("\n[完成] 迁移成功！")

if __name__ == '__main__':
    migrate()
