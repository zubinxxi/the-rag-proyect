import sqlite3
import os

DB_PATH = os.path.join("backend", "db", "chat_history.db")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

try:
    cursor.execute('UPDATE users SET email = ? WHERE username = ?', ('user1@example.com', 'adonis'))
    conn.commit()
except Exception as e:
    error_msg = str(e).lower()
    if "email" in error_msg:
        print("MATCHED EMAIL")
    elif "username" in error_msg:
        print("MATCHED USERNAME")
    else:
        print("NO MATCH:", error_msg)
