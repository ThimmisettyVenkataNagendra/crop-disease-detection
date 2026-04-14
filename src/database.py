import sqlite3

DB_NAME = "crop_disease.db"

def get_connection():
    conn = sqlite3.connect(
        DB_NAME,
        timeout=10,
        check_same_thread=False
    )
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS farmers (
            mobile TEXT PRIMARY KEY,
            location TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mobile TEXT,
            disease TEXT,
            confidence REAL,
            remedy TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS unknown_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mobile TEXT,
            image_path TEXT,
            confidence REAL,
            status TEXT DEFAULT 'Pending'
            
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expert_knowledge (
            disease TEXT PRIMARY KEY,
            remedy TEXT
        )
    """)

    conn.commit()
    conn.close()
