import sqlite3
import os

DB_PATH = os.path.join("backend", "db", "chat_history.db")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

try:
    cursor.execute('UPDATE users SET email = ? WHERE username = ?', ('user1@example.com', 'adonis'))
    conn.commit()
except Exception as e:
    print(repr(e))
    print(str(e).lower())
