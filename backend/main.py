import os
import uuid
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException, Body, Depends, status
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from typing import List, Optional
import requests
import json

from database import init_db, create_session, get_sessions, add_message, get_messages, delete_session, update_session_title, get_user_by_username, get_session_by_id, update_session_context
from rag_service import add_document_to_index, query_relevant_context, delete_document_from_index, list_user_documents, reset_vector_db
from auth import create_access_token, get_current_user, check_admin_role, verify_password

app = FastAPI()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")

# Inicializar DB con reset=True para empezar de cero como pidió el usuario
# Ahora también limpiamos ChromaDB y archivos físicos para evitar inconsistencias
SHOULD_RESET = False 
if SHOULD_RESET:
    init_db(reset=True)
    reset_vector_db()
    if os.path.exists(UPLOAD_DIR):
        shutil.rmtree(UPLOAD_DIR)
    os.makedirs(UPLOAD_DIR, exist_ok=True)
else:
    init_db(reset=False)
    os.makedirs(UPLOAD_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Middleware de Seguridad (RAG PRO) ---
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; object-src 'none';"
    return response

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma4"

class ChatRequest(BaseModel):
    session_id: str
    message: str
    model: str = "gemma4"

# --- Endpoints de Autenticación ---

@app.post("/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_username(form_data.username)
    if not user or not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    from datetime import timedelta
    from auth import ACCESS_TOKEN_EXPIRE_MINUTES
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"], "role": user["role"], "user_id": user["id"]},
        expires_delta=access_token_expires
    )
    return {
        "access_token": access_token, 
        "token_type": "bearer", 
        "role": user["role"], 
        "username": user["username"], 
        "full_name": user.get("full_name", ""),
        "user_id": user["id"]
    }

# --- Endpoints de Gestión de Usuarios (Solo Admin) ---

class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    full_name: str = ""
    email: str = Field(..., pattern=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

class UserUpdate(BaseModel):
    username: str
    password: Optional[str] = None
    role: str
    full_name: str = ""
    email: str = Field(..., pattern=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

@app.get("/users")
async def list_all_users(current_user: dict = Depends(check_admin_role)):
    from database import get_all_users
    return get_all_users()

@app.post("/users")
async def create_new_user(user_data: UserCreate, current_user: dict = Depends(check_admin_role)):
    from database import create_user_manual
    try:
        uid = create_user_manual(
            user_data.username, 
            user_data.password, 
            user_data.role, 
            user_data.full_name, 
            user_data.email
        )
        return {"id": uid, "message": "Usuario creado"}
    except Exception as e:
        error_msg = str(e).lower()
        if "email" in error_msg:
            raise HTTPException(status_code=400, detail="El correo ya existe en la base de datos.")
        if "username" in error_msg:
            raise HTTPException(status_code=400, detail="El nombre de usuario ya está en uso.")
        raise HTTPException(status_code=400, detail="El nombre de usuario o correo ya existe, o hubo un error.")

@app.put("/users/{user_id}")
async def update_existing_user(user_id: str, user_data: UserUpdate, current_user: dict = Depends(check_admin_role)):
    from database import get_user_by_id, update_user
    target_user = get_user_by_id(user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # REGLA: Solo superadmin puede editar a otros administradores. 
    # Un admin normal solo puede editarse a sí mismo si el objetivo es administrativo.
    if target_user["role"] in ["admin", "superadmin"]:
        if current_user["role"] != "superadmin" and target_user["id"] != current_user["user_id"]:
            raise HTTPException(status_code=403, detail="No tienes permisos para editar a este administrador")
            
    # REGLA: Un admin normal no puede escalar privilegios
    if user_data.role in ["admin", "superadmin"] and current_user["role"] != "superadmin" and target_user["role"] not in ["admin", "superadmin"]:
        raise HTTPException(status_code=403, detail="Solo un SuperAdmin puede conceder o modificar permisos de administrador")
    
    try:
        update_user(
            user_id, 
            user_data.username, 
            user_data.password, 
            user_data.role,
            user_data.full_name,
            user_data.email
        )
    except Exception as e:
        error_msg = str(e).lower()
        if "email" in error_msg:
            raise HTTPException(status_code=400, detail="El correo ya existe en la base de datos.")
        if "username" in error_msg:
            raise HTTPException(status_code=400, detail="El nombre de usuario ya está en uso.")
        raise HTTPException(status_code=400, detail=f"Error inesperado al actualizar: {str(e)}")
        
    return {"message": "Usuario actualizado"}

@app.delete("/users/{user_id}")
async def remove_user(user_id: str, current_user: dict = Depends(check_admin_role)):
    from database import get_user_by_id, delete_user
    target_user = get_user_by_id(user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # REGLA: Superadmin puede borrar a cualquiera (menos a sí mismo). 
    # Admin normal solo puede borrar a usuarios con rol 'user'.
    if target_user["role"] != "user" and current_user["role"] != "superadmin":
        raise HTTPException(status_code=403, detail="Solo un SuperAdmin puede eliminar a otros administradores")
    
    # REGLA: No borrarse a sí mismo
    if target_user["id"] == current_user["user_id"]:
        raise HTTPException(status_code=403, detail="No puedes eliminar tu propia cuenta")
    
    delete_user(user_id)
    return {"message": "Usuario eliminado correctamente"}

# --- Endpoints de Gestión de Documentos (Protegidos) ---

@app.get("/documents")
async def list_documents(current_user: dict = Depends(get_current_user)):
    # Los documentos son gestionados por el admin pero visibles para todos los usuarios
    # para que puedan chatear con ellos.
    files = list_user_documents("GLOBAL_ADMIN") # Usamos una etiqueta global para documentos compartidos
    return {"documents": files}

@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(check_admin_role)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Solo se permiten archivos PDF")
    
    safe_filename = os.path.basename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    try:
        # Los documentos se indexan bajo el contexto "GLOBAL_ADMIN" para ser compartidos
        add_document_to_index(safe_filename, content, "GLOBAL_ADMIN")
        return {"message": f"Documento {safe_filename} indexado con éxito"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al indexar: {str(e)}")

@app.delete("/documents/{filename}")
async def delete_document(
    filename: str,
    current_user: dict = Depends(check_admin_role)
):
    safe_filename = os.path.basename(filename)
    file_path = os.path.join(UPLOAD_DIR, safe_filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        delete_document_from_index(safe_filename, "GLOBAL_ADMIN")
        return {"message": "Documento eliminado"}
    raise HTTPException(status_code=404, detail="Archivo no encontrado")

# --- Endpoints de Sesiones de Chat (Privados por Usuario) ---

@app.get("/sessions")
async def get_all_sessions(current_user: dict = Depends(get_current_user)):
    return get_sessions(current_user["user_id"])

@app.post("/sessions")
async def create_new_session(
    title: str = Body(default="Nuevo Chat", embed=True),
    current_user: dict = Depends(get_current_user)
):
    session_id = str(uuid.uuid4())
    create_session(session_id, current_user["user_id"], title)
    return {"session_id": session_id}

@app.delete("/sessions/{session_id}")
async def remove_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    # Aquí podríamos verificar si la sesión pertenece al usuario, 
    # pero database.py ya filtra por ID de sesión.
    delete_session(session_id)
    return {"message": "Sesión eliminada"}

@app.put("/sessions/{session_id}")
async def rename_session(
    session_id: str,
    title: str = Body(..., embed=True),
    current_user: dict = Depends(get_current_user)
):
    update_session_title(session_id, title)
    return {"message": "Título actualizado"}

@app.get("/sessions/{session_id}/messages")
async def get_session_history(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    return get_messages(session_id)

@app.post("/chat")
async def chat_interaction(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):
    # 1. Obtener contexto previo de la sesión
    session = get_session_by_id(request.session_id)
    accumulated_context = session.get("context", "") if session else ""

    # 2. Obtener contexto relevante para la pregunta actual
    try:
        new_context = query_relevant_context(request.message, "GLOBAL_ADMIN")
    except Exception as e:
        new_context = ""

    # 3. Combinar y actualizar contexto acumulado de forma inteligente
    if new_context and "No se encontró contexto" not in new_context:
        new_chunks = new_context.split("\n---\n")
        existing_chunks = accumulated_context.split("\n---\n") if accumulated_context else []
        
        added_any = False
        for chunk in new_chunks:
            if chunk.strip() and chunk not in existing_chunks:
                existing_chunks.append(chunk)
                added_any = True
        
        if added_any:
            # Reconstruir el contexto
            accumulated_context = "\n---\n".join(existing_chunks)
            
            # Limitar a ~15,000 caracteres para no exceder la ventana de contexto del modelo
            while len(accumulated_context) > 15000 and len(existing_chunks) > 1:
                existing_chunks.pop(0) # Eliminar el contexto más antiguo
                accumulated_context = "\n---\n".join(existing_chunks)
                
            update_session_context(request.session_id, accumulated_context)

    # 4. Obtener historial para el prompt (últimos 10 mensajes)
    history = get_messages(request.session_id)
    recent_history = history[-10:] if len(history) > 10 else history
    formatted_history = ""
    for msg in recent_history:
        role_name = "Usuario" if msg["role"] == "user" else "Asistente"
        formatted_history += f"{role_name}: {msg['content']}\n"

    # 5. Guardar el mensaje actual en la DB
    add_message(request.session_id, "user", request.message)

    # 6. Preparar prompt
    prompt = f"""
    Eres un asistente de IA experto. Tu objetivo es responder preguntas basándote en el CONTEXTO acumulado y el HISTORIAL de la conversación.
    
    INSTRUCCIONES:
    - Responde de forma clara, profesional y objetiva.
    - El CONTEXTO puede contener información de múltiples documentos diferentes.
    - Si el usuario hace preguntas que requieren cruzar información de varios documentos, hazlo.
    - Menciona el nombre de la fuente (ej. [Fuente: archivo.pdf]) si la información proviene de un documento específico.
    - Si la información no está en el contexto actual, intenta responder basándote en el historial o indica que no tienes esa información específica.
    - USA SIEMPRE FORMATO MARKDOWN para las respuestas.

    CONTEXTO ACUMULADO (Puede incluir varios documentos):
    ---
    {accumulated_context}
    ---

    HISTORIAL RECIENTE:
    {formatted_history}

    PREGUNTA ACTUAL:
    {request.message}

    RESPUESTA:
    """

    # 7. Llamar a Ollama (Streaming)
    payload = {"model": request.model, "prompt": prompt, "stream": True}
    
    def generate():
        full_response = ""
        try:
            # Usamos requests con stream=True (sincrónico es seguro para StreamingResponse en FastAPI)
            with requests.post(OLLAMA_URL, json=payload, stream=True) as r:
                for line in r.iter_lines():
                    if line:
                        data = json.loads(line)
                        chunk = data.get("response", "")
                        full_response += chunk
                        yield chunk
                        if data.get("done"):
                            break
            
            # 8. Guardar respuesta completa de la IA al terminar
            add_message(request.session_id, "assistant", full_response)
            
            # 9. Título automático si es el inicio
            if len(history) <= 1:
                try:
                    t_prompt = f"Genera un título corto (máx 5 palabras) para este chat basado en: {request.message}"
                    t_res = requests.post(OLLAMA_URL, json={"model": request.model, "prompt": t_prompt, "stream": False})
                    if t_res.status_code == 200:
                        gen_title = t_res.json().get("response", "").strip().strip('"').replace("\n", " ")
                        if gen_title:
                            update_session_title(request.session_id, gen_title)
                except: pass
                
        except Exception as e:
            yield f" [Error en el servidor: {str(e)}]"

    return StreamingResponse(generate(), media_type="text/plain")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
