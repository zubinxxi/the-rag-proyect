import streamlit as st
from utils.api import login

def render_login():
    # Vertical spacing
    st.markdown('<div style="height: 5vh;"></div>', unsafe_allow_html=True)
    
    # Create columns for centering
    col1, col2, col3 = st.columns([1, 1.8, 1])
    
    with col2:
        # Load logo as base64 for perfect alignment within the markdown div
        import base64
        import os
        logo_path = "assets/img/logo.png"
        if os.path.exists(logo_path):
            with open(logo_path, "rb") as f:
                logo_b64 = base64.b64encode(f.read()).decode()
            logo_html = f'<img src="data:image/png;base64,{logo_b64}" width="200" style="margin-bottom: 20px;">'
        else:
            logo_html = ""

        # Header section centered with logo integrated
        st.markdown(f"""
            <div style="text-align: center; margin-bottom: 2rem;">
                {logo_html}
                <h1 style="color: var(--primary); margin-top: 0; margin-bottom: 0.5rem; font-weight: bold; letter-spacing: -0.02em;"><span style="font-size: 3.5rem;">🤖</span> AMP AI</h1>
                <p style="color: var(--text-muted); font-size: 1.1rem;">Inicia sesión para continuar</p>
            </div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form", clear_on_submit=False):
            st.markdown('<label style="font-weight: 600; font-size: 0.9rem; color: var(--text-main);">Usuario</label>', unsafe_allow_html=True)
            username = st.text_input("Usuario", icon=":material/person:", placeholder="Tu nombre de usuario", label_visibility="collapsed")
            
            st.markdown('<div style="height: 1rem;"></div>', unsafe_allow_html=True)
            
            st.markdown('<label style="font-weight: 600; font-size: 0.9rem; color: var(--text-main);">Contraseña</label>', unsafe_allow_html=True)
            password = st.text_input("Contraseña", type="password", icon=":material/lock:", placeholder="••••••••", label_visibility="collapsed")
            
            st.markdown('<div style="height: 1.5rem;"></div>', unsafe_allow_html=True)
            submit = st.form_submit_button("Entrar", use_container_width=True)
            
            if submit:
                if not username or not password:
                    st.error("Por favor, ingresa usuario y contraseña.")
                else:
                    with st.spinner("Autenticando..."):
                        user_data, error = login(username, password)
                        if user_data:
                            st.session_state.user = user_data
                            st.rerun()
                        else:
                            st.markdown(f'<p class="login-error">❌ {error}</p>', unsafe_allow_html=True)
        
        # Footer / Tip section centered
        st.markdown("""
            <div style="margin-top: 2.5rem; text-align: center; font-size: 0.85rem; color: var(--text-muted); padding: 1.25rem; border: 1px dashed var(--border); border-radius: 16px; background: white;">
                <code style="color: var(--primary); font-weight: 600;">Bienvenidos al sistema AMP AI!!</code> 
            </div>
        """, unsafe_allow_html=True)
