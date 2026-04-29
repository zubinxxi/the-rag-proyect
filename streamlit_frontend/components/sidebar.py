import streamlit as st
from utils.api import fetch_sessions, delete_session, create_session, fetch_documents, upload_document, delete_document, fetch_messages, update_session

def render_sidebar():
    with st.sidebar:
        # Header - Logo
        st.markdown('<h2 style="color: var(--primary); margin-bottom: 1rem; font-weight: bold; font-size: 2rem;"><span style="font-size: 2.5rem;">🤖</span> AMP AI</h2>', unsafe_allow_html=True)
        
        # Model Selection
        selected_model = st.selectbox(
            "Modelo de IA",
            ["gemma4", "llama3.2"],
            index=0,
            help="Selecciona el modelo de lenguaje para tus respuestas"
        )
        st.session_state.selected_model = selected_model
        
        st.markdown('<hr style="margin: 0.5rem 0; border: none; border-top: 1px solid var(--border); opacity: 0.5;">', unsafe_allow_html=True)

        # Action Buttons
        col_chat, col_users = st.columns(2)
        with col_chat:
            if st.button(":material/chat: Chat", key="new_chat_btn", use_container_width=True, type="primary"):
                st.session_state.active_session = "NEW_TEMPORARY_CHAT"
                st.session_state.messages = []
                st.session_state.loaded_session = "NEW_TEMPORARY_CHAT"
                st.rerun()
        with col_users:
            if st.session_state.user["role"] in ["admin", "superadmin"]:
                if st.button(":material/groups: Usuarios", key="users_btn", use_container_width=True):
                    st.session_state.show_users = True
                    st.rerun()
            else:
                st.empty() # Placeholder for alignment
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Sessions List
        st.markdown('<div class="list-container"><h3 class="section-title">Mis Chats</h3></div>', unsafe_allow_html=True)
        sessions = fetch_sessions()
        for s in sessions:
            col_name, col_options = st.columns([4, 1])
            with col_name:
                is_active = st.session_state.active_session == s["id"]
                btn_type = "primary" if is_active else "secondary"
                if st.button(s["title"][:25] + ("..." if len(s["title"])>25 else ""), key=f"sess_{s['id']}", use_container_width=True, type=btn_type):
                    st.session_state.active_session = s["id"]
                    st.session_state.show_users = False
                    st.session_state.messages = fetch_messages(s["id"])
                    st.session_state.loaded_session = s["id"]
                    st.rerun()
            with col_options:
                with st.popover(":material/more_vert:", help="Opciones"):
                    st.markdown("##### ⚙️ Opciones")
                    
                    # Renombrar
                    new_title = st.text_input("Editar nombre", value=s["title"], key=f"ren_in_{s['id']}")
                    if st.button("Guardar cambios", key=f"save_ren_{s['id']}", type="primary", use_container_width=True):
                        if update_session(s["id"], new_title):
                            st.rerun()
                    
                    st.markdown("---")
                    
                    # Eliminar
                    st.markdown("⚠️ **Zona de peligro**")
                    if st.button("Eliminar este chat", key=f"del_btn_{s['id']}", type="secondary", use_container_width=True):
                        if delete_session(s["id"]):
                            if st.session_state.active_session == s["id"]:
                                st.session_state.active_session = None
                                st.session_state.messages = []
                                st.session_state.loaded_session = None
                            st.rerun()
        
        st.markdown('<hr style="margin: 1rem 0; border: none; border-top: 1px solid var(--border);">', unsafe_allow_html=True)

        # Documents List
        documents = fetch_documents()
        st.markdown(f'<div class="list-container"><h3 class="section-title">Documentos ({len(documents)})</h3></div>', unsafe_allow_html=True)
        
        for doc in documents:
            if st.session_state.user["role"] in ["admin", "superadmin"]:
                col_doc, col_del_doc = st.columns([4, 1])
                with col_doc:
                    st.markdown(f'<div class="list-item"><span style="font-size: 0.8rem; opacity: 0.8;">{doc}</span></div>', unsafe_allow_html=True)
                with col_del_doc:
                    with st.popover(":material/delete:", help="Eliminar documento"):
                        st.markdown("¿Eliminar este documento?")
                        if st.button("Sí, eliminar", key=f"confirm_del_doc_{doc}", type="primary", use_container_width=True):
                            delete_document(doc)
                            st.rerun()
            else:
                st.markdown(f'<div class="list-item"><span style="font-size: 0.8rem; opacity: 0.8;">{doc}</span></div>', unsafe_allow_html=True)

        st.markdown('<hr style="margin: 1rem 0; border: none; border-top: 1px solid var(--border);">', unsafe_allow_html=True)
        
        # Upload Footer
        if st.session_state.user["role"] in ["admin", "superadmin"]:
            if "uploader_key" not in st.session_state:
                st.session_state.uploader_key = 0
            
            uploaded_file = st.file_uploader(
                "Subir PDF", 
                type=["pdf"], 
                key=f"pdf_uploader_{st.session_state.uploader_key}",
                label_visibility="collapsed"
            )
            
            if uploaded_file is not None:
                with st.spinner("Subiendo..."):
                    success, msg = upload_document(uploaded_file.getvalue(), uploaded_file.name)
                
                if success:
                    st.session_state.uploader_key += 1
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        else:
            st.markdown('<p style="font-size: 0.75rem; color: var(--text-muted); text-align: center;">Solo administradores pueden subir documentos.</p>', unsafe_allow_html=True)
        st.markdown('<div style="margin-top: 2rem; "></div>', unsafe_allow_html=True)
        with st.container(border=True):
            col1, col2 = st.columns([2, 1])
            with col1:
                st.markdown(f'<div style="padding-bottom: 1.5rem; font-weight: 500;"><h3 class="section-title">Usuario Autenticado:</h3> <span style="font-weight: bold;">👤 {st.session_state.user["full_name"]}</span></div>', unsafe_allow_html=True)
            with col2:
                if st.button("Salir", key="logout_btn", help="Cerrar sesión", use_container_width=True):
                    st.session_state.user = None
                    st.session_state.active_session = None
                    st.session_state.loaded_session = None
                    st.session_state.messages = []
                    st.rerun()
