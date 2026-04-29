# RAG PRO - Chat Multidocumento con IA Local

Este es un sistema de chat basado en RAG (Retrieval-Augmented Generation) que permite subir documentos PDF y chatear con ellos utilizando una IA local.

## Características
- **IA 100% Local**: Utiliza **Ollama** con soporte para múltiples modelos.
- **Modelos Soportados**: Optimizado para `llama3.2` y `deepseek-r1:14b`.
- **Base de Datos Vectorial**: ChromaDB para búsqueda semántica eficiente.
- **Autenticación**: Sistema de Login con roles (User, Admin, SuperAdmin).
- **Interfaz Moderna**: Dashboard interactivo diseñado con **Streamlit**.

## Requisitos Previos
1. [Ollama](https://ollama.com/) instalado y ejecutándose.
2. Modelos descargados:
   - `ollama pull llama3.2`
   - `ollama pull deepseek-r1:14b`
3. Python 3.10 o superior.

## Configuración e Instalación

### 1. Backend (FastAPI)
Navega a la carpeta `backend`, crea un entorno virtual e instala las dependencias:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Linux/macOS
# .\venv\Scripts\activate  # En Windows
pip install -r requirements.txt
```

Para iniciar el servidor:
```bash
uvicorn main:app --reload
```

### 2. Frontend (Streamlit)
Navega a la carpeta `streamlit_frontend` e instala las dependencias (si las hay específicas) o simplemente inicia la aplicación:
```bash
cd ../streamlit_frontend
# Asegúrate de tener streamlit instalado: pip install streamlit
streamlit run app.py
```

## Acceso al Sistema
El sistema cuenta con gestión de usuarios. Para pruebas iniciales:
- **Usuario**: (Consulte con su administrador o revise la base de datos inicial).

## Estructura del Proyecto
- `/backend`: Lógica de FastAPI, RAG, Seguridad y ChromaDB.
- `/streamlit_frontend`: Interfaz de usuario interactiva en Streamlit.
- `requirements.txt`: Dependencias generales del proyecto.

---
© 2026 RAG Pro Project
