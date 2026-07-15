import sqlite3
import os

def migrate_database():
    """迁移数据库，为ProductPN表添加新字段"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'lms.db')
    
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='product_pns'")
        table_exists = cursor.fetchone()
        
        if not table_exists:
            print("Table 'product_pns' does not exist")
            return
        
        # 获取当前表结构
        cursor.execute("PRAGMA table_info(product_pns)")
        columns = {row[1] for row in cursor.fetchall()}
        
        # 定义需要添加的字段
        new_columns = [
            ('fru', 'VARCHAR(50)'),
            ('memory_type', 'VARCHAR(50)'),
            ('capacity', 'VARCHAR(50)'),
            ('generation', 'VARCHAR(50)'),
            ('frequency', 'VARCHAR(50)'),
            ('name', 'VARCHAR(100)'),
            ('supplier', 'VARCHAR(100)'),
            ('supplier_part_number', 'VARCHAR(100)'),
            ('die_wafer_tech_package', 'VARCHAR(200)')
        ]
        
        # 添加不存在的字段
        for column_name, column_type in new_columns:
            if column_name not in columns:
                try:
                    alter_sql = f"ALTER TABLE product_pns ADD COLUMN {column_name} {column_type}"
                    cursor.execute(alter_sql)
                    print(f"Added column: {column_name}")
                except sqlite3.OperationalError as e:
                    if "duplicate column name" in str(e):
                        print(f"Column {column_name} already exists, skipping")
                    else:
                        raise
        
        conn.commit()
        print("Database migration completed successfully!")
        
    except Exception as e:
        print(f"Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
