import streamlit as st
import pandas as pd
from utils.api import fetch_users, create_user, update_user, delete_user

@st.dialog("Gestión de Usuarios", width="medium", dismissible=True, on_dismiss=lambda: st.session_state.update({"show_users": False}))
def render_user_management():
    # State for editing
    if "editing_user" not in st.session_state:
        st.session_state.editing_user = None
    
    users = fetch_users()
    
    # Render Form
    st.markdown("### Registrar / Editar Usuario")
    
    # Helper to clear editing state
    def cancel_edit():
        st.session_state.editing_user = None
    
    with st.form("user_mgmt_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        # Pre-fill if editing
        edit_u = st.session_state.editing_user
        
        with col1:
            username = st.text_input(
                "Nombre de Usuario", 
                value=edit_u["username"] if edit_u else "",
                placeholder="Ej: adm_central",
                disabled=edit_u is not None # Usually we don't change username if it's the unique ID
            )
            full_name = st.text_input("Nombres y Apellidos", value=edit_u.get("full_name", "") if edit_u else "", placeholder="Ej: Juan Perez")
        with col2:
            email = st.text_input("Correo Electrónico", value=edit_u.get("email", "") if edit_u else "", placeholder="Ej: usuario@correo.com")
            password = st.text_input("Contraseña", type="password", placeholder="Mínimo 6 caracteres" + (" (dejar en blanco para mantener)" if edit_u else ""))
            
        role_list = ["user", "admin", "superadmin"]
        role_idx = role_list.index(edit_u["role"]) if edit_u else 0
        role = st.selectbox(
            "Permisos del Sistema", 
            role_list, 
            index=role_idx,
            format_func=lambda x: {
                "user": "Colaborador (Consultas)",
                "admin": "Administrador (Gestión)",
                "superadmin": "Super Administrador (Control Total)"
            }.get(x, x)
        )
        
        if edit_u:
            col_sub1, col_sub2 = st.columns(2)
            with col_sub1:
                submit = st.form_submit_button("Actualizar Usuario", type="primary", use_container_width=True)
            with col_sub2:
                if st.form_submit_button("Cancelar Edición", use_container_width=True):
                    cancel_edit()
                    st.rerun()
        else:
            submit = st.form_submit_button("Guardar Nuevo Usuario", type="primary", use_container_width=True)
        
        if submit:
            if not username:
                st.error("El nombre de usuario es obligatorio.")
            elif not email:
                st.error("El correo electrónico es obligatorio.")
            else:
                if edit_u:
                    # Update mode
                    is_super = st.session_state.user["role"] == "superadmin"
                    if edit_u["role"] in ["admin", "superadmin"] and not is_super and edit_u["id"] != st.session_state.user["user_id"]:
                        st.error("Solo un SuperAdmin puede editar a otros administradores.")
                    else:
                        success, msg = update_user(edit_u["id"], username, password, role, full_name, email)
                        if success:
                            st.success("Usuario actualizado correctamente.")
                            st.session_state.editing_user = None
                            st.rerun()
                        else:
                            st.error(msg)
                else:
                    # Create mode
                    if not password:
                        st.error("La contraseña es obligatoria para nuevos usuarios.")
                    else:
                        success, msg = create_user(username, password, role, full_name, email)
                        if success:
                            st.success("Usuario creado correctamente.")
                            st.rerun()
                        else:
                            st.error(msg)
                            
    st.divider()
    
    # Render Table
    st.markdown("### Usuarios Registrados")
    
    if users:
        with st.container(height=400):
            for u in users:
                col_name, col_role, col_actions = st.columns([3, 2, 1.5])
                
                is_self = u["id"] == st.session_state.user["user_id"]
                is_admin_or_super = u["role"] in ["admin", "superadmin"]
                
                with col_name:
                    display_name = u.get('full_name') if u.get('full_name') else u['username']
                    name_display = f"**{display_name}**"
                    if is_self:
                          name_display += " (Tú)"
                    st.markdown(name_display)
                    
                    subtext = f"@{u['username']}"
                    if u.get('email'):
                        subtext += f" • {u['email']}"
                    st.markdown(f"<span style='font-size: 0.8em; color: gray;'>{subtext}</span>", unsafe_allow_html=True)
                
                with col_role:
                    if u['role'] == 'superadmin':
                        st.markdown("🟣 SuperAdmin")
                    elif u['role'] == 'admin':
                        st.markdown("🔴 Admin")
                    else:
                        st.markdown("🔵 Usuario")
                        
                with col_actions:
                    c1, c2 = st.columns(2)
                    with c1:
                        # Edit button
                        if st.button(":material/edit:", key=f"edit_user_{u['id']}", help="Editar usuario"):
                            st.session_state.editing_user = u
                            st.rerun()
                    with c2:
                        # Delete button
                        # Jerarquía: SuperAdmin puede borrar a todos (menos sí mismo). 
                        # Admin solo puede borrar a roles no-administrativos.
                        is_current_super = st.session_state.user["role"] == "superadmin"
                        can_delete = not is_self and (is_current_super or not is_admin_or_super)
                        if can_delete:
                            with st.popover(":material/delete:"):
                                st.markdown("¿Eliminar este usuario?")
                                if st.button("Sí, eliminar", key=f"confirm_del_{u['id']}", type="primary", use_container_width=True):
                                    success, msg = delete_user(u['id'])
                                    if success:
                                        st.rerun()
                                    else:
                                        st.error(msg)
                        else:
                            st.empty()
                
                st.markdown("<hr style='margin: 0.2rem 0; opacity: 0.3;'>", unsafe_allow_html=True)
