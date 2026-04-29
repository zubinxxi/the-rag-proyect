---
trigger: always_on
---

🛡️ Protocolo de Seguridad: RAG PRO
Este documento establece las reglas de cumplimiento de seguridad para el desarrollo y despliegue del sistema RAG PRO.

1. Protección de la Capa de Datos (RAG & ChromaDB)
   Aislamiento de Tenencia (Multi-tenancy): Todas las consultas vectoriales deben incluir obligatoriamente un filtro de metadatos (where={"user_id": current_user_id}) para evitar brechas de seguridad de acceso indirecto (IDOR).

Sanitización de Documentos: Antes de la vectorización, se debe verificar que el contenido de los PDF no contenga secuencias de escape que puedan manipular el comportamiento de la base de datos o el motor de búsqueda.

Prevención de Exfiltración: Los agentes de IA no deben tener permisos de escritura sobre los archivos fuente originales una vez procesados.

2. Seguridad en el Ciclo de Vida de la IA
   Prompt Injection: Se deben implementar capas de "System Prompt" que prohíban explícitamente a la IA revelar información sobre la infraestructura, contraseñas de otros usuarios o rutas del sistema.

Control de Modelos: Solo se permite la ejecución de modelos locales (llama3.2, gemma4) a través de la API de Ollama, prohibiendo cualquier llamada a APIs externas que puedan comprometer la soberanía de los datos.

3. Hardening de Infraestructura (Local/Servidor)
   Gestión de Firewall: Dado el uso de ufw, el puerto de Ollama (11434) y el backend de FastAPI (8000) deben estar bloqueados para cualquier tráfico externo, permitiendo únicamente conexiones locales o mediante un túnel seguro autenticado.

Entorno de Ejecución: El sistema debe ejecutarse bajo un usuario de sistema sin privilegios de sudo. Queda terminantemente prohibido ejecutar uvicorn o streamlit como root.

Gestión de Secretos: El uso de archivos .env es obligatorio para el JWT_SECRET_KEY y las credenciales de base de datos. Estos archivos deben estar incluidos en .gitignore.

4. Desarrollo Seguro (Reglas para Cursor/Antigravity)
   Validación de Rutas: Cualquier función que maneje archivos debe usar os.path.basename() y validar que la ruta de destino esté dentro del directorio de trabajo permitido para prevenir ataques de Path Traversal.

Headers de Seguridad: FastAPI debe configurar obligatoriamente los headers X-Content-Type-Options: nosniff y Content-Security-Policy para mitigar riesgos en el frontend de Streamlit.

Tokens y Sesiones: Los tokens JWT deben tener una duración máxima de 8 horas y utilizar algoritmos de cifrado robustos (HS256 o superior).
