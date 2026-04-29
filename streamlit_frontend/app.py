import streamlit as st
import os

# Page config must be the first Streamlit command
st.set_page_config(
    page_title="RAG Pro",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

from components.login import render_login
from components.sidebar import render_sidebar
from components.chat import render_chat
from components.user_management import render_user_management

def inject_custom_css():
    """Injects CSS to match the React frontend as much as possible."""
    css = """
    <style>
    /* Variables */
    :root {
      --primary: #2563eb;
      --primary-hover: #1d4ed8;
      --bg-main: #f8fafc;
      --bg-sidebar: #ffffff;
      --bg-chat: #f1f5f9;
      --text-main: #1e293b;
      --text-muted: #64748b;
      --border: #e2e8f0;
      --radius: 12px;
    }

    /* General Streamlit Overrides */
    .stApp {
        background-color: var(--bg-main);
        color: var(--text-main);
        font-family: 'Inter', system-ui, sans-serif;
    }
    
    /* Login Styles */
    .login-container {
      margin-top: 5vh;
      display: flex;
      flex-direction: column;
      align-items: center;
    }
    
    /* Target the Streamlit form to act as the login card */
    [data-testid="stForm"] {
      background: white !important;
      padding: 3rem !important;
      border-radius: 24px !important;
      box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04) !important;
      border: 1px solid var(--border) !important;
    }
    
    [data-testid="stForm"] .stButton button {
        width: 100%;
        margin-top: 1rem;
    }

    .login-error {
      color: #ef4444;
      font-size: 0.85rem;
      margin-top: 0.5rem;
      text-align: center;
    }
    
    /* Sidebar specific overrides */
    [data-testid="stSidebar"] {
        background-color: var(--bg-sidebar);
        border-right: 1px solid var(--border);
    }
    
    /* Custom classes used in markdown */
    .sidebar-header { margin-bottom: 2rem; }
    /* Style for the user info card in sidebar */
    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {
      background-color: #f8fafc !important;
      border-radius: 16px !important;
      border: 1px solid var(--border) !important;
      box-shadow: 0 4px 12px rgba(0,0,0,0.05) !important;
      padding: 1.25rem !important;
      margin-bottom: 1.5rem !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }
    .section-title {
      font-size: 0.75rem;
      font-weight: 700;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 1rem;
    }
    .list-item {
      padding: 0.75rem;
      border-radius: 8px;
      margin-bottom: 0.25rem;
      font-size: 0.9rem;
    }
    
    /* Button overrides to look more like the React app */
    .stButton>button {
        border-radius: var(--radius) !important;
    }
    .stButton>button[kind="primary"] {
        background-color: var(--primary) !important;
        border-color: var(--primary) !important;
        color: white !important;
    }
    .stButton>button[kind="primary"]:hover {
        background-color: var(--primary-hover) !important;
        border-color: var(--primary-hover) !important;
    }
    
    /* Chat input overrides */
    .stChatInputContainer {
        border-radius: 16px !important;
        border: 1px solid var(--border) !important;
        box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1) !important;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def init_session_state():
    if "user" not in st.session_state:
        st.session_state.user = None
    if "active_session" not in st.session_state:
        st.session_state.active_session = None
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "show_users" not in st.session_state:
        st.session_state.show_users = False

def main():
    init_session_state()
    inject_custom_css()

    if not st.session_state.user:
        render_login()
    else:
        render_sidebar()
        
        # Check if we need to show the user management modal/dialog
        if st.session_state.show_users and st.session_state.user["role"] in ["admin", "superadmin"]:
            render_user_management()
        else:
            render_chat()

if __name__ == "__main__":
    main()
