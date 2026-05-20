import sqlite3
import os
import sys
from datetime import datetime

if getattr(sys, 'frozen', False):
    DB_FILE = os.path.join(os.path.dirname(sys.executable), "typing_history.db")
else:
    DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "typing_history.db")

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            test_name TEXT,
            language TEXT,
            layout TEXT,
            duration INTEGER,
            elapsed_time INTEGER,
            gross_wpm REAL,
            net_wpm REAL,
            accuracy REAL,
            backspaces INTEGER,
            errors INTEGER,
            strokes INTEGER
        )
    """)
    
    # Check if username column exists in history table, if not add it
    cursor.execute("PRAGMA table_info(history)")
    columns = [col[1] for col in cursor.fetchall()]
    if "username" not in columns:
        cursor.execute("ALTER TABLE history ADD COLUMN username TEXT DEFAULT 'Guest'")
        
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT,
            is_online INTEGER DEFAULT 0,
            online_uid TEXT
        )
    """)
    # Insert default Guest user if not exists
    cursor.execute("INSERT OR IGNORE INTO users (username) VALUES ('Guest')")
    conn.commit()
    conn.close()

def create_local_user(username):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    conn.close()
    return success

def get_all_users():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT username, email, is_online FROM users ORDER BY id ASC")
    users = cursor.fetchall()
    conn.close()
    return users



def log_test_result(username, test_name, language, layout, duration, elapsed_time, gross_wpm, net_wpm, accuracy, backspaces, errors, strokes):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO history (username, date, test_name, language, layout, duration, elapsed_time, gross_wpm, net_wpm, accuracy, backspaces, errors, strokes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (username, date_str, test_name, language, layout, duration, elapsed_time, gross_wpm, net_wpm, accuracy, backspaces, errors, strokes))
    conn.commit()
    conn.close()

def get_history(username, limit=50):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM history WHERE username = ? ORDER BY id DESC LIMIT ?", (username, limit))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_statistics(username):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*), AVG(net_wpm), AVG(accuracy), MAX(net_wpm) FROM history WHERE username = ?", (username,))
    stats = cursor.fetchone()
    
    # Get recent 7 tests for progress trends
    cursor.execute("SELECT date, net_wpm FROM history WHERE username = ? ORDER BY id DESC LIMIT 7", (username,))
    recent = cursor.fetchall()
    recent.reverse() # Oldest to newest
    
    conn.close()
    
    return {
        "total_tests": stats[0] or 0,
        "avg_speed": round(stats[1], 1) if stats[1] else 0.0,
        "avg_accuracy": round(stats[2], 1) if stats[2] else 0.0,
        "max_speed": round(stats[3], 1) if stats[3] else 0.0,
        "recent_trends": recent
    }

# Initialize database on module load
init_db()
