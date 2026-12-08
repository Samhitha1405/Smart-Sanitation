# utils/auth.py
import streamlit as st
import hashlib
import json
import os
from datetime import datetime

# User storage file
USERS_FILE = "data/users.json"

# Default users (in production, use proper database and password hashing)
DEFAULT_USERS = {
    "user": {
        "password": "user123",  # In production, use hashed passwords
        "role": "user",
        "name": "Regular User"
    },
    "officer": {
        "password": "officer123",
        "role": "officer",
        "name": "Municipal Officer"
    },
    "admin": {
        "password": "admin123",
        "role": "officer",
        "name": "Administrator"
    }
}

def init_users():
    """Initialize users file if it doesn't exist"""
    if not os.path.exists(USERS_FILE):
        os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)
        with open(USERS_FILE, 'w') as f:
            json.dump(DEFAULT_USERS, f, indent=2)

def load_users():
    """Load users from file"""
    init_users()
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except:
        return DEFAULT_USERS.copy()

def save_users(users):
    """Save users to file"""
    os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def hash_password(password):
    """Simple password hashing (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_login(username, password):
    """Verify user credentials"""
    users = load_users()
    if username in users:
        # Simple comparison (in production, compare hashed passwords)
        if users[username]["password"] == password:
            return users[username]
    return None

def get_user_role():
    """Get current user's role from session state"""
    return st.session_state.get('user_role', None)

def is_authenticated():
    """Check if user is authenticated"""
    return st.session_state.get('authenticated', False)

def login_user(username, password):
    """Login user and set session state"""
    user = verify_login(username, password)
    if user:
        st.session_state['authenticated'] = True
        st.session_state['username'] = username
        st.session_state['user_role'] = user['role']
        st.session_state['user_name'] = user['name']
        return True
    return False

def logout_user():
    """Logout user and clear session state"""
    st.session_state['authenticated'] = False
    st.session_state['username'] = None
    st.session_state['user_role'] = None
    st.session_state['user_name'] = None

def show_login_page():
    """Display attractive login page"""
    st.markdown("""
    <style>
    .login-container {
        max-width: 500px;
        margin: 0 auto;
        padding: 3rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.2);
    }
    .login-title {
        text-align: center;
        color: white;
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }
    .login-subtitle {
        text-align: center;
        color: rgba(255,255,255,0.9);
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .stForm {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        st.markdown('<h1 class="login-title">🚯 Swachh Basti</h1>', unsafe_allow_html=True)
        st.markdown('<p class="login-subtitle">Smart Sanitation Management System</p>', unsafe_allow_html=True)
        
        with st.form("login_form"):
            st.markdown("### 🔐 Sign In")
            username = st.text_input("Username", placeholder="Enter your username", key="login_username")
            password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_password")
            submit = st.form_submit_button("🚀 Login", use_container_width=True, type="primary")
            
            if submit:
                if login_user(username, password):
                    st.success(f"✅ Welcome, {st.session_state['user_name']}!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password")
        
        st.markdown("---")
        with st.expander("📋 Demo Credentials"):
            st.markdown("""
            **User Account:**
            - Username: `user`
            - Password: `user123`
            
            **Officer Account:**
            - Username: `officer`
            - Password: `officer123`
            
            **Admin Account:**
            - Username: `admin`
            - Password: `admin123`
            """)
        st.markdown('</div>', unsafe_allow_html=True)

