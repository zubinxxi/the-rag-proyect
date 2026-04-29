import sqlite3
import os
from datetime import datetime
import uuid
# Importamos desde auth para las contraseñas iniciales
from auth import get_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), "db", "chat_history.db")

def get_db_connection():
    return sqlite3.connect(DB_PATH, timeout=30)

def init_db(reset=False):
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Si pedimos reset, borramos la DB vieja para empezar de cero
    if reset and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print("Base de datos reiniciada.")

    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabla de Usuarios
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE,
            password_hash TEXT,
            role TEXT,
            full_name TEXT DEFAULT '',
            email TEXT UNIQUE
        )
    ''')
    
    # Tabla de Sesiones (Chat) - añadimos user_id y context
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            user_id TEXT,
            title TEXT,
            context TEXT DEFAULT '',
            created_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Tabla de Mensajes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            role TEXT,
            content TEXT,
            timestamp TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    ''')
    
    conn.commit()

    # Crear usuarios iniciales si la tabla está vacía
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        initial_users = [
            ("sysadmin", "admin123", "superadmin", "Administrador", "sysadmin@example.com")
        ]
        for uname, pwd, role, fname, email in initial_users:
            uid = str(uuid.uuid4())
            u_hash = get_password_hash(pwd)
            cursor.execute('INSERT INTO users (id, username, password_hash, role, full_name, email) VALUES (?, ?, ?, ?, ?, ?)',
                           (uid, uname, u_hash, role, fname, email))
        conn.commit()
        print("Usuarios iniciales creados.")

    conn.close()

def get_user_by_username(username):
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        return dict(user) if user else None
    finally:
        conn.close()

def create_session(session_id, user_id, title="Nuevo Chat"):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO sessions (id, user_id, title, created_at) VALUES (?, ?, ?, ?)', 
                       (session_id, user_id, title, datetime.now()))
        conn.commit()
    finally:
        conn.close()

def get_sessions(user_id):
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sessions WHERE user_id = ? ORDER BY created_at DESC', (user_id,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

def add_message(session_id, role, content):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)', 
                       (session_id, role, content, datetime.now()))
        conn.commit()
    finally:
        conn.close()

def get_messages(session_id):
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM messages WHERE session_id = ? ORDER BY timestamp ASC', (session_id,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

def delete_session(session_id):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM messages WHERE session_id = ?', (session_id,))
        cursor.execute('DELETE FROM sessions WHERE id = ?', (session_id,))
        conn.commit()
    finally:
        conn.close()

def update_session_title(session_id, title):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('UPDATE sessions SET title = ? WHERE id = ?', (title, session_id))
        conn.commit()
    finally:
        conn.close()

def get_session_by_id(session_id):
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sessions WHERE id = ?', (session_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def update_session_context(session_id, context):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('UPDATE sessions SET context = ? WHERE id = ?', (context, session_id))
        conn.commit()
    finally:
        conn.close()

# --- Gestión de Usuarios ---

def get_all_users():
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, role, full_name, email FROM users')
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

def create_user_manual(username, password, role, full_name='', email=''):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        uid = str(uuid.uuid4())
        pw_hash = get_password_hash(password)
        cursor.execute('INSERT INTO users (id, username, password_hash, role, full_name, email) VALUES (?, ?, ?, ?, ?, ?)',
                       (uid, username, pw_hash, role, full_name, email))
        conn.commit()
        return uid
    finally:
        conn.close()

def update_user(user_id, username, password=None, role=None, full_name='', email=''):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        if password:
            pw_hash = get_password_hash(password)
            cursor.execute('UPDATE users SET username = ?, password_hash = ?, role = ?, full_name = ?, email = ? WHERE id = ?',
                           (username, pw_hash, role, full_name, email, user_id))
        else:
            cursor.execute('UPDATE users SET username = ?, role = ?, full_name = ?, email = ? WHERE id = ?',
                           (username, role, full_name, email, user_id))
        
        conn.commit()
    finally:
        conn.close()

def delete_user(user_id):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # Borrar primero sus mensajes y sesiones para mantener integridad
        cursor.execute('SELECT id FROM sessions WHERE user_id = ?', (user_id,))
        session_ids = [row[0] for row in cursor.fetchall()]
        for s_id in session_ids:
            cursor.execute('DELETE FROM messages WHERE session_id = ?', (s_id,))
        cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
        # Borrar usuario
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()
    finally:
        conn.close()

def get_user_by_id(user_id):
    conn = get_db_connection()
    try:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None
    finally:
        conn.close()
