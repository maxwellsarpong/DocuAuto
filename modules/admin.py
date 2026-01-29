"""
Audit Log & Settings Module - Simplified for SQLite
"""
import streamlit as st
from database.models import User
from utils.audit import get_audit_logs, cleanup_old_audit_logs, format_audit_log, get_user_display
from utils.security import hash_password
from config.settings import FIRM_NAME, FIRM_ADDRESS, FIRM_PHONE, FIRM_EMAIL
from datetime import datetime


def view_audit_logs(db):
    """View audit logs with filtering"""
    st.subheader("🔍 Audit Log")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        days = st.slider("Days to Show", 7, 365, 30)
    
    with col2:
        action_filter = st.text_input("Filter by Action", placeholder="e.g., generate_document")
    
    with col3:
        st.write("")  # spacer
    
    # Get logs
    logs = get_audit_logs(db, days=days, action=action_filter if action_filter else None)
    
    if not logs:
        st.info("No audit logs found")
        return
    
    # Display logs
    for log in logs:
        formatted = format_audit_log(log)
        # Resolve user display using cached helper
        user_display = get_user_display(db, formatted.get('user_id'))

        with st.expander(f"{formatted['timestamp']} - {user_display} - {formatted['action']}", expanded=False):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**User:** {user_display}")
                st.write(f"**Action:** {formatted['action']}")
                st.write(f"**Entity:** {formatted['entity_type']} (ID: {formatted['entity_id']})")
                st.write(f"**Description:** {formatted['description']}")
                st.write(f"**IP Address:** {formatted['ip_address']}")
            
            with col2:
                st.write(f"**Timestamp:** {formatted['timestamp']}")


def manage_users(db):
    """Manage users and permissions (SQLite)
    """
    st.subheader("👨‍💼 User Management")
    
    tab1, tab2 = st.tabs(["View Users", "Add User"])
    
    with tab1:
        cur = db.cursor()
        cur.execute("SELECT * FROM users ORDER BY created_at DESC")
        users = cur.fetchall()
        
        if not users:
            st.info("No users found")
        else:
            for user in users:
                with st.expander(f"👤 {user['full_name']} (@{user['username']})", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Email:** {user['email']}")
                        st.write(f"**Role:** {user['role']}")
                        st.write(f"**Status:** {'Active' if user['is_active'] else 'Inactive'}")
                        st.write(f"**Created:** {user['created_at']}")
                    
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_u_{user['id']}"):
                            st.session_state.editing_user = user['id']
                        
                        if user['is_active']:
                            if st.button("🔒 Deactivate", key=f"deact_{user['id']}"):
                                cur.execute("UPDATE users SET is_active = 0 WHERE id = ?", (user['id'],))
                                db.commit()
                                st.success("User deactivated")
                                st.rerun()
                        elif not user['is_active']:
                            if st.button("🔒 activate", key=f"deact_{user['id']}"):
                                cur.execute("UPDATE users SET is_active = 1 WHERE id = ?", (user['id'],))
                                db.commit()
                                st.success("User activated")
                                st.rerun()
                        
                        
    
    with tab2:
        with st.form("add_user_form"):
            full_name = st.text_input("Full Name")
            username = st.text_input("Username")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            password_confirm = st.text_input("Confirm Password", type="password")
            role = st.selectbox("Role", ["admin", "attorney", "paralegal", "staff"])
            
            submit = st.form_submit_button("Add User")
            
            if submit:
                if not all([full_name, username, email, password, password_confirm]):
                    st.error("All fields are required")
                    return
                
                if password != password_confirm:
                    st.error("Passwords don't match")
                    return
                
                # Check if user exists
                cur.execute("SELECT * FROM users WHERE username = ?", (username,))
                if cur.fetchone():
                    st.error("User with this username already exists")
                    return
                
                User.create(db, username, email, full_name, hash_password(password), role)
                st.success(f"✅ User '{username}' created successfully!")
                st.rerun()


def manage_branding(db):
    """Manage firm branding and settings via direct SQL"""
    st.subheader("🎨 Branding & Settings")

    cur = db.cursor()
    cur.execute("SELECT * FROM branding_settings LIMIT 1")
    branding = cur.fetchone()

    if not branding:
        # create an empty row
        cur.execute("INSERT INTO branding_settings (created_at, updated_at) VALUES (CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)")
        db.commit()
        cur.execute("SELECT * FROM branding_settings LIMIT 1")
        branding = cur.fetchone()

    # Use dict-like access
    b = branding
    with st.form("branding_form"):
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Firm Information**")
            firm_name = st.text_input("Firm Name", value=b['firm_name'] or FIRM_NAME if b['firm_name'] else FIRM_NAME, placeholder="Your Law Firm, LLC")
            firm_address = st.text_area("Address", value=b['firm_address'] or FIRM_ADDRESS if b['firm_address'] else FIRM_ADDRESS, placeholder="Ablekuma, Accra - Ghana")
            firm_phone = st.text_input("Phone", value=b['firm_phone'] or FIRM_PHONE if b['firm_phone'] else FIRM_PHONE, placeholder="+233 24 990 8178")

        with col2:
            st.write("**Contact Information**")
            firm_email = st.text_input("Email", value=b['firm_email'] or FIRM_EMAIL if b['firm_email'] else FIRM_EMAIL, placeholder="info@lawfirm.com")
            firm_website = st.text_input("Website", value=b['firm_website'] or "www.lawfirm.com", placeholder="www.lawfirm.com")
            footer_text = st.text_area("Footer Text", value=b['footer_text'] or "", placeholder="Confidential - Attorney-Client Privileged")

        col1, col2 = st.columns(2)
        with col1:
            primary_color = st.color_picker("Primary Color", value=b['primary_color'] or "#003366")
        with col2:
            secondary_color = st.color_picker("Secondary Color", value=b['secondary_color'] or "#0066CC")

        submit = st.form_submit_button("Save Settings")
        if submit:
            cur.execute('''UPDATE branding_settings SET firm_name = ?, firm_address = ?, firm_phone = ?, firm_email = ?, firm_website = ?, footer_text = ?, primary_color = ?, secondary_color = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?''', (
                firm_name, firm_address, firm_phone, firm_email, firm_website, footer_text, primary_color, secondary_color, b['id']
            ))
            db.commit()
            st.success("✅ Branding settings saved!")
