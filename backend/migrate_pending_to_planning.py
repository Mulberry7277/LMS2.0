import sqlite3
import os

def migrate():
    print("Connecting to database...")
    db_path = os.path.join(os.path.dirname(__file__), 'data', 'lms.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # 查看当前有多少 Pending 工单
        cursor.execute("SELECT COUNT(*) FROM work_orders WHERE status = 'Pending'")
        count = cursor.fetchone()[0]
        print(f"Found {count} work orders with status 'Pending'")

        if count > 0:
            cursor.execute("UPDATE work_orders SET status = 'Planning' WHERE status = 'Pending'")
            conn.commit()
            print(f"Successfully updated {count} work orders from 'Pending' to 'Planning'")
        else:
            print("No work orders need updating")

        # 同时将 Reporting 状态的工单更新为 Reviewing
        cursor.execute("SELECT COUNT(*) FROM work_orders WHERE status = 'Reporting'")
        reporting_count = cursor.fetchone()[0]
        print(f"Found {reporting_count} work orders with status 'Reporting'")

        if reporting_count > 0:
            cursor.execute("UPDATE work_orders SET status = 'Reviewing' WHERE status = 'Reporting'")
            conn.commit()
            print(f"Successfully updated {reporting_count} work orders from 'Reporting' to 'Reviewing'")

        print("Migration completed successfully!")

    except Exception as e:
        print(f"Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
