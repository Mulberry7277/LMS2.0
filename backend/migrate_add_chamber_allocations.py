"""
迁移脚本: 创建 chamber_allocations 表

字段:
  id             INTEGER  主键
  wo_id          TEXT     外键 → work_orders.id（级联删除）
  chamber_id     INTEGER  外键 → chambers.id（级联删除）
  machine_count  INTEGER  该WO在此温箱中占用的机器台数
  start_date     TEXT     进箱日期 YYYY-MM-DD
  end_date       TEXT     出箱日期 YYYY-MM-DD
  status         TEXT     planned / in_progress / completed / cancelled
  created_at     TEXT     创建时间 YYYY-MM-DD HH:MM

运行方式:
    cd backend
    python migrate_add_chamber_allocations.py
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lms.db')


def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name FROM sqlite_master WHERE type='table' AND name='chamber_allocations'
    """)
    exists = cursor.fetchone()

    if exists:
        print("[1/1] chamber_allocations 表已存在，跳过。")
    else:
        print("[1/1] 创建 chamber_allocations 表...")
        cursor.execute("""
            CREATE TABLE chamber_allocations (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                wo_id         TEXT    NOT NULL REFERENCES work_orders(id) ON DELETE CASCADE,
                chamber_id    INTEGER NOT NULL REFERENCES chambers(id)    ON DELETE CASCADE,
                machine_count INTEGER NOT NULL DEFAULT 1,
                start_date    TEXT    NOT NULL,
                end_date      TEXT    NOT NULL,
                status        TEXT    NOT NULL DEFAULT 'planned',
                created_at    TEXT
            )
        """)
        cursor.execute("CREATE INDEX ix_chamber_allocations_wo_id      ON chamber_allocations(wo_id)")
        cursor.execute("CREATE INDEX ix_chamber_allocations_chamber_id ON chamber_allocations(chamber_id)")
        conn.commit()
        print("  -> 完成（含索引）")

    print("\n[验证] chamber_allocations 表字段:")
    cursor.execute("PRAGMA table_info(chamber_allocations)")
    cols = [row[1] for row in cursor.fetchall()]
    print(f"  {cols}")

    conn.close()
    print("\n[完成] 迁移结束。")


if __name__ == '__main__':
    migrate()
