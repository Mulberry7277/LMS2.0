import sqlite3

def migrate():
    print("Connecting to database...")
    import os
    db_path = os.path.join(os.path.dirname(__file__), 'data', 'lms.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        print("Creating system_sequences table if not exists...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_sequences (
                name VARCHAR(50) PRIMARY KEY,
                current_value INTEGER NOT NULL DEFAULT 0
            )
        ''')
        
        # Create index on name (though it is primary key, sqlite creates index for PK automatically, 
        # but to be safe and match sqlalchemy index=True)
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS ix_system_sequences_name ON system_sequences (name)
        ''')

        conn.commit()
        print("Migration completed successfully!")
        
    except Exception as e:
        print(f"Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
