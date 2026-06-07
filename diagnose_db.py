import sqlite3
import os

# 1. Print current working directory
print(f"📍 Your terminal is currently running here: {os.getcwd()}")

db_path = "database.db"
if not os.path.exists(db_path):
    print("❌ No 'database.db' file exists in this directory yet!")
else:
    print(f"✅ Found 'database.db' in this folder! Size: {os.path.getsize(db_path)} bytes.")
    
    # 2. Open and read data directly
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        print(f"👥 Total registered users found: {user_count}")
    except sqlite3.OperationalError:
        print("❌ Cannot read 'users' table.")

    try:
        cursor.execute("SELECT COUNT(*) FROM history")
        history_count = cursor.fetchone()[0]
        print(f"💊 Total drug analysis entries found: {history_count}")
    except sqlite3.OperationalError:
        print("❌ Cannot read 'history' table.")
        
    conn.close()