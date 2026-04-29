import streamlit as st
from utils.api import fetch_messages, create_session, send_chat_message

def render_chat():
    # Initialize loaded_session tracker if not present
    if "loaded_session" not in st.session_state:
        st.session_state.loaded_session = None

    current = st.session_state.active_session

    # Detect session change: reload messages when the active session differs from what's loaded
    if current and current != "NEW_TEMPORARY_CHAT":
        if st.session_state.loaded_session != current:
            st.session_state.messages = fetch_messages(current)
            st.session_state.loaded_session = current
    elif current == "NEW_TEMPORARY_CHAT":
        if st.session_state.loaded_session != "NEW_TEMPORARY_CHAT":
            st.session_state.messages = []
            st.session_state.loaded_session = "NEW_TEMPORARY_CHAT"
    # No session selected welcome message
    if not st.session_state.active_session and not st.session_state.messages:
        st.markdown(f'''
        <div style="text-align: center; margin-top: 10%; color: var(--text-muted);">
            <h3>¡Hola {st.session_state.user.get("full_name", "Usuario")}!</h3>
            <p>Selecciona un chat o simplemente escribe aquí abajo para empezar.</p>
        </div>
        ''', unsafe_allow_html=True)

    # Display chat messages
    st.markdown('<div class="chat-messages">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        
        # We use Streamlit's native chat message for better rendering, 
        # but try to style it to match if possible (Streamlit's native is quite good though)
        with st.chat_message(role):
            st.markdown(content)
            
    st.markdown('</div>', unsafe_allow_html=True)

    # Chat Input and Generating State
    if "generating" not in st.session_state:
        st.session_state.generating = False
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None

    # Styling for the chat interface
    st.markdown(f"""
        <style>
        /* Contenedor general de mensajes */
        .stChatMessage {{
            padding: 1rem;
            margin-bottom: 0.5rem;
        }}
        
        /* Mensajes del usuario: Fondo azulado, letras blancas */
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {{
            background-color: #1165c9 !important;
            color: white !important;
            border-radius: 20px !important;
            margin-left: 15% !important;
            border: none !important;
        }}
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) p {{
            color: white !important;
        }}
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) svg {{
            fill: white !important;
        }}

        /* Mensajes del asistente: Fondo gris claro */
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {{
            background-color: #f1f3f6 !important;
            color: #1f1f1f !important;
            border-radius: 20px !important;
            margin-right: 15% !important;
            border: none !important;
        }}
        
        .stop-container {{
            position: fixed;
            bottom: 5rem;
            left: 50%;
            transform: translateX(-50%);
            z-index: 9999;
            width: auto;
            min-width: 200px;
        }}
        .stop-container button {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            border-radius: 10px !important;
        }}
        </style>
    """, unsafe_allow_html=True)

    # 1. Render Stop Button IF generating
    if st.session_state.generating:
        st.markdown('<div class="stop-container">', unsafe_allow_html=True)
        if st.button("⏹️ Detener Respuesta", type="primary", key="stop_btn"):
            st.session_state.generating = False
            st.session_state.pending_prompt = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # 2. Render Chat Input (Disabled if generating)
    # Mostramos el input siempre, pero bloqueado si está generando
    new_prompt = st.chat_input(
        "Haz una pregunta o inicia un chat...", 
        disabled=st.session_state.generating,
        key="chat_input_widget"
    )
    
    if new_prompt:
        st.session_state.messages.append({"role": "user", "content": new_prompt})
        st.session_state.pending_prompt = new_prompt
        st.session_state.generating = True
        st.rerun()

    # 3. Execution Logic
    if st.session_state.generating and st.session_state.pending_prompt:
        prompt = st.session_state.pending_prompt
        
        current_session_id = st.session_state.active_session
        if not current_session_id or current_session_id == "NEW_TEMPORARY_CHAT":
            current_session_id = create_session("Iniciando...")
            st.session_state.active_session = current_session_id
            st.session_state.loaded_session = current_session_id
        
        if current_session_id:
            model_to_use = st.session_state.get("selected_model", "gemma4")
            
            with st.chat_message("assistant"):
                spinner_placeholder = st.empty()
                message_placeholder = st.empty()
                full_response = ""
                
                try:
                    # Iniciamos el generador
                    gen = send_chat_message(current_session_id, prompt, model=model_to_use)
                    
                    # Mostramos el spinner mientras esperamos el primer fragmento (el "pensado")
                    first_chunk = None
                    with spinner_placeholder:
                        with st.spinner("Consultando documentos..."):
                            try:
                                first_chunk = next(gen)
                            except StopIteration:
                                pass
                    
                    # Limpiamos el spinner y empezamos a mostrar el texto
                    spinner_placeholder.empty()
                    
                    if first_chunk:
                        full_response += first_chunk
                        message_placeholder.markdown(full_response + "▌")
                        
                        for chunk in gen:
                            if not st.session_state.generating:
                                break
                            full_response += chunk
                            message_placeholder.markdown(full_response + "▌")
                    
                    message_placeholder.markdown(full_response)
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                except Exception as e:
                    spinner_placeholder.empty()
                    st.error(f"Error: {str(e)}")
                
                st.session_state.generating = False
                st.session_state.pending_prompt = None
                st.rerun()
        else:
            st.error("Error al crear la sesión.")
            st.session_state.generating = False
            st.session_state.pending_prompt = None
            st.rerun()
