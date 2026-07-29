# RAG Pro — Guía para Agentes

## Proyecto
Chat RAG local sobre PDFs. Backend: FastAPI+SQLite+ChromaDB+JWT. Frontend: Streamlit. LLM: Ollama (local).

## Inicio rápido
```bash
# Terminal 1 — Backend
cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
uvicorn main:app --reload          # http://localhost:8000

# Terminal 2 — Frontend
cd streamlit_frontend && pip install -r requirements.txt
streamlit run app.py               # http://localhost:8501
```

Ollama debe estar corriendo localmente con `ollama pull llama3.2` y `ollama pull gemma4`.

## Credenciales
Superadmin por defecto: `sysadmin` / `admin123` (creado al inicializar la BD).

## Notas de arquitectura
- **Entrypoint del backend**: `backend/main.py`
- **Entrypoint del frontend**: `streamlit_frontend/app.py` (Streamlit, **no** React — README_LINUX.md está desactualizado)
- **Flujo de auth**: JWT (HS256, expira en 8h) vía `/auth/login`; contraseñas hasheadas con `pbkdf2_sha256`
- **Roles**: `user` (solo lectura), `admin` (gestiona docs/usuarios), `superadmin` (control total)
- **Contexto de sesión** se acumula por chat en la columna `sessions.context` de SQLite, con tope de ~15k caracteres
- **Ámbito de documentos**: Todos indexados bajo el user_id `GLOBAL_ADMIN` (compartidos entre usuarios)
- **Modelo por defecto**: `gemma4` para chat; `llama3.2` para embeddings
- **URL base de la API**: variable de entorno `API_BASE_URL` (por defecto `http://localhost:8000`)

## Testing / Lint / CI
Sin configurar. No se encontró framework de tests, linter, formateador ni type checker.

## Reset
```bash
python reset_db.py                  # Elimina y recrea la BD SQLite + crea superadmin por defecto
# Reset manual completo: borrar backend/db/ (SQLite + ChromaDB) y backend/uploads/
```

## Reglas de seguridad (preservadas de `.agents/rules/ragsecurity.md`)
- Todas las consultas vectoriales **deben** filtrar por `user_id` en metadatos (`where={"user_id": ...}`)
- Sanitizar texto de PDFs (bytes nulos, secuencias de escape) antes de indexar
- Usar `os.path.basename()` en todas las rutas de archivo; validar que el destino esté dentro del directorio permitido
- Secreto JWT vía `.env` (`SECRET_KEY`), mínimo HS256, expiración máxima 8h
- FastAPI debe definir `X-Content-Type-Options: nosniff` y `Content-Security-Policy`
- No ejecutar uvicorn/streamlit como root
- Bloquear puertos 11434 (Ollama) y 8000 (FastAPI) del tráfico externo mediante firewall
