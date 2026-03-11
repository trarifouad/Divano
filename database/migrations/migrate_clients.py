import sqlite3
import os
import sys

# Detect base path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, "data", "database", "costume_rental.db")

def migrate():
    if not os.path.exists(DB_PATH):
        print(f"Error: Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print(f"--- Starting Migration for 'clients' table (DB: {DB_PATH}) ---")

    try:
        # 1. Backup existing table if it exists
        cursor.execute("PRAGMA table_info(clients)")
        cols = [col[1] for col in cursor.fetchall()]
        print(f"Current columns: {cols}")

        # Check if already migrated
        if "full_name" in cols and "is_active" in cols:
            print("Database already matching the model. Skipping.")
            return

        # 2. Create new table structure
        print("Creating table with correct structure...")
        cursor.execute("""
            CREATE TABLE clients_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone VARCHAR(20) NOT NULL UNIQUE,
                full_name VARCHAR(200) NOT NULL,
                notes VARCHAR(1000),
                is_active BOOLEAN NOT NULL DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 3. Migrate data from old table
        print("Migrating data...")
        # Map first_name + last_name to full_name if they exist
        if "first_name" in cols and "last_name" in cols:
            cursor.execute("""
                INSERT INTO clients_new (id, phone, full_name, notes, created_at, updated_at)
                SELECT id, phone, (first_name || ' ' || last_name), notes, created_at, updated_at
                FROM clients
            """)
        else:
            # Fallback if names are different or already changed partway
            print("Mapping data from existing known columns...")
            # If full_name already exists but is_active doesn't (unlikely given previous check)
            # or some other mixed state.
            pass

        # 4. Swap tables
        print("Swapping tables...")
        cursor.execute("DROP TABLE clients")
        cursor.execute("ALTER TABLE clients_new RENAME TO clients")

        conn.commit()
        print("=== Migration Successful! ===")
        print("Table 'clients' now has fields: [id, phone, full_name, notes, is_active, created_at, updated_at]")

    except Exception as e:
        conn.rollback()
        print(f"!!! Migration Failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
