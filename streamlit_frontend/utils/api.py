import requests
import streamlit as st
import os

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

def get_headers():
    if "user" in st.session_state and st.session_state.user:
        return {
            "Authorization": f"Bearer {st.session_state.user['access_token']}"
        }
    return {}

# --- Authentication ---
def login(username, password):
    url = f"{BASE_URL}/auth/login"
    data = {"username": username, "password": password}
    response = requests.post(url, data=data)
    if response.status_code == 200:
        return response.json(), None
    else:
        try:
            return None, response.json().get("detail", "Credenciales inválidas")
        except:
            return None, "Error de conexión"

# --- Sessions ---
def fetch_sessions():
    response = requests.get(f"{BASE_URL}/sessions", headers=get_headers())
    if response.status_code == 200:
        return response.json()
    return []

def create_session(title="Nuevo Chat"):
    response = requests.post(f"{BASE_URL}/sessions", headers=get_headers(), json={"title": title})
    if response.status_code == 200:
        return response.json().get("session_id")
    return None

def delete_session(session_id):
    response = requests.delete(f"{BASE_URL}/sessions/{session_id}", headers=get_headers())
    return response.status_code == 200

def update_session(session_id, title):
    response = requests.put(f"{BASE_URL}/sessions/{session_id}", headers=get_headers(), json={"title": title})
    return response.status_code == 200

def fetch_messages(session_id):
    response = requests.get(f"{BASE_URL}/sessions/{session_id}/messages", headers=get_headers())
    if response.status_code == 200:
        return response.json()
    return []

def send_chat_message(session_id, message, model="gemma4"):
    response = requests.post(
        f"{BASE_URL}/chat", 
        headers=get_headers(),
        json={"session_id": session_id, "message": message, "model": model},
        stream=True
    )
    if response.status_code == 200:
        for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
            if chunk:
                yield chunk
    else:
        yield f"Error: {response.status_code}"

# --- Documents ---
def fetch_documents():
    response = requests.get(f"{BASE_URL}/documents", headers=get_headers())
    if response.status_code == 200:
        return response.json().get("documents", [])
    return []

def upload_document(file_bytes, filename):
    files = {"file": (filename, file_bytes, "application/pdf")}
    response = requests.post(f"{BASE_URL}/upload", headers=get_headers(), files=files)
    if response.status_code == 200:
        return True, "Documento subido"
    else:
        return False, response.json().get("detail", "Error al subir")

def delete_document(filename):
    response = requests.delete(f"{BASE_URL}/documents/{filename}", headers=get_headers())
    return response.status_code == 200

# --- Users (Admin only) ---
def fetch_users():
    response = requests.get(f"{BASE_URL}/users", headers=get_headers())
    if response.status_code == 200:
        return response.json()
    return []

def create_user(username, password, role, full_name="", email=""):
    response = requests.post(
        f"{BASE_URL}/users", 
        headers=get_headers(),
        json={"username": username, "password": password, "role": role, "full_name": full_name, "email": email}
    )
    if response.status_code == 200:
        return True, "Usuario creado"
    try:
        data = response.json()
        detail = data.get("detail", "Error al crear usuario")
        if isinstance(detail, list) and len(detail) > 0:
            return False, f"El correo o los datos tienen formato incorrecto."
        return False, detail
    except requests.exceptions.JSONDecodeError:
        return False, "Error al crear usuario: Respuesta no válida del servidor"

def update_user(user_id, username, password, role, full_name="", email=""):
    data = {
        "username": username, 
        "role": role,
        "full_name": full_name,
        "email": email
    }
    if password:
        data["password"] = password
    response = requests.put(
        f"{BASE_URL}/users/{user_id}", 
        headers=get_headers(),
        json=data
    )
    if response.status_code == 200:
        return True, "Usuario actualizado"
    try:
        data = response.json()
        detail = data.get("detail", "Error al actualizar usuario")
        if isinstance(detail, list) and len(detail) > 0:
            return False, f"El correo o los datos tienen formato incorrecto."
        return False, detail
    except requests.exceptions.JSONDecodeError:
        return False, "Error al actualizar usuario: Respuesta no válida del servidor"

def delete_user(user_id):
    response = requests.delete(f"{BASE_URL}/users/{user_id}", headers=get_headers())
    if response.status_code == 200:
        return True, "Usuario eliminado"
    return False, response.json().get("detail", "Error al eliminar usuario")
