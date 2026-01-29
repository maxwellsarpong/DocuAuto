"""
Authentication and authorization utilities
"""
from functools import wraps
import streamlit as st
from config.settings import ROLES
from database.models import User
from utils.security import verify_password


def login_user(username: str, password: str, db):
    """Authenticate user"""
    user = User.get_by_username(db, username)
    if user:
        # Convert sqlite3.Row to dict-like access
        hashed_pw = user['hashed_password'] if hasattr(user, '__getitem__') else user[3]
        is_active = user['is_active'] if hasattr(user, '__getitem__') else user[7]
        if verify_password(password, hashed_pw) and is_active:
            return user
    return None


def require_role(*allowed_roles):
    """Decorator to check if user has required role"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user_role = st.session_state.get("user_role")
            if user_role not in allowed_roles:
                st.error(f"❌ Access Denied. Required role: {', '.join(allowed_roles)}")
                st.stop()
            return func(*args, **kwargs)
        return wrapper
    return decorator


def check_permission(user_role: str, permission: str) -> bool:
    """Check if user role has specific permission"""
    role_permissions = ROLES.get(user_role, [])
    return permission in role_permissions


def get_user_permissions(user_role: str) -> list:
    """Get all permissions for a user role"""
    return ROLES.get(user_role, [])


def require_login():
    """Check if user is logged in"""
    if "user_id" not in st.session_state or st.session_state.user_id is None:
        st.error("❌ Please log in to access this page")
        st.stop()
    return st.session_state.get("user_id")


def init_session_state():
    """Initialize session state variables"""
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "username" not in st.session_state:
        st.session_state.username = None
    if "user_role" not in st.session_state:
        st.session_state.user_role = None
    if "user_email" not in st.session_state:
        st.session_state.user_email = None
