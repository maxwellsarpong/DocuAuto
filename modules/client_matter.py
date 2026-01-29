"""
Client & Matter Management Module - Simplified for SQLite
"""
import streamlit as st
from database.models import Client, Matter
from utils.audit import log_action
from utils.security import encrypt_data, decrypt_data


def manage_clients(db):
    """Manage clients"""
    st.subheader("👥 Client Management")
    
    tab1, tab2 = st.tabs(["View Clients", "Add Client"])
    
    with tab1:
        clients = Client.get_all(db)
        
        if not clients:
            st.info("No clients found")
        else:
            for client in clients:
                with st.expander(f"👤 {client['name']}", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Email:** {client['email']}")
                        st.write(f"**Phone:** {client['phone']}")
                        st.write(f"**Address:** {client['address']}")
                        st.write(f"**City:** {client['city']}, **State:** {client['state']}, **ZIP:** {client['zip_code']}")
                        st.write(f"**Created:** {client['created_at']}")
                        
                        # Show matters
                        matters = Matter.get_by_client(db, client['id'])
                        if matters:
                            st.write(f"**Matters ({len(matters)}):**")
                            for matter in matters:
                                st.write(f"  - {matter['title']} ({matter['matter_number']})")
                    
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_{client['id']}"):
                            st.session_state.editing_client = client['id']
                        
                        if st.button("🗑️ Deactivate", key=f"del_{client['id']}"):
                            cur = db.cursor()
                            cur.execute("UPDATE clients SET is_active = 0 WHERE id = ?", (client['id'],))
                            db.commit()
                            log_action(
                                db, st.session_state.user_id,
                                action="deactivate_client",
                                entity_type="Client",
                                entity_id=client['id']
                            )
                            st.success("Client deactivated")
                            st.rerun()
    
    with tab2:
        with st.form("add_client_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Client Name", placeholder="Maxwell Sarpong")
                email = st.text_input("Email")
                phone = st.text_input("Phone", placeholder="+233 24 990 8178")
            
            with col2:
                address = st.text_input("Address", placeholder="Ablekuma, Accra - Ghana")
                city = st.text_input("City")
                state = st.text_input("State", max_chars=2)
                zip_code = st.text_input("ZIP Code")
            
            submit = st.form_submit_button("Add Client")
            
            if submit:
                if not name or not email:
                    st.error("Name and Email are required")
                    return
                
                # Check if email exists
                cur = db.cursor()
                cur.execute("SELECT * FROM clients WHERE email = ?", (email,))
                if cur.fetchone():
                    st.error("Client with this email already exists")
                    return
                
                client_id = Client.create(db, name, email, phone, address, city, state, zip_code)
                
                log_action(
                    db, st.session_state.user_id,
                    action="create_client",
                    entity_type="Client",
                    entity_id=client_id,
                    description=f"Created new client: {name}"
                )
                
                st.success(f"✅ Client '{name}' added successfully!")
                st.rerun()


def manage_matters(db):
    """Manage matters (cases/projects)"""
    st.subheader("📋 Matter Management")
    
    tab1, tab2 = st.tabs(["View Matters", "Add Matter"])
    
    with tab1:
        cur = db.cursor()
        cur.execute("SELECT * FROM matters WHERE status = 'active'")
        matters = cur.fetchall()
        
        if not matters:
            st.info("No matters found")
        else:
            # Filter by client
            clients = Client.get_all(db)
            client_filter = st.selectbox("Filter by Client", ["All"] + [c['name'] for c in clients])
            
            filtered = matters
            if client_filter != "All":
                client = next((c for c in clients if c['name'] == client_filter), None)
                if client:
                    filtered = [m for m in matters if m['client_id'] == client['id']]
            
            for matter in filtered:
                with st.expander(f"📄 {matter['title']} ({matter['matter_number']})", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        client_obj = Client.get_by_id(db, matter['client_id'])
                        st.write(f"**Client:** {client_obj['name'] if client_obj else 'Unknown'}")
                        st.write(f"**Matter Number:** {matter['matter_number']}")
                        st.write(f"**Type:** {matter['matter_type']}")
                        st.write(f"**Status:** {matter['status']}")
                        st.write(f"**County:** {matter['county']}")
                        if matter['case_caption']:
                            st.write(f"**Case Caption:** {matter['case_caption']}")
                        if matter['description']:
                            st.write(f"**Description:** {matter['description']}")
                        st.write(f"**Created:** {matter['created_at']}")
                    
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_m_{matter['id']}"):
                            st.session_state.editing_matter = matter['id']
                        
                        if st.button("Close", key=f"close_{matter['id']}"):
                            cur.execute("UPDATE matters SET status = 'closed' WHERE id = ?", (matter['id'],))
                            db.commit()
                            log_action(
                                db, st.session_state.user_id,
                                action="close_matter",
                                entity_type="Matter",
                                entity_id=matter['id']
                            )
                            st.success("Matter closed")
                            st.rerun()
    
    with tab2:
        clients = Client.get_all(db)
        
        if not clients:
            st.warning("No clients found. Add a client first.")
        else:
            with st.form("add_matter_form"):
                client_options = {c['name']: c['id'] for c in clients}
                selected_client = st.selectbox("Select Client", list(client_options.keys()))
                client_id = client_options[selected_client]
                
                col1, col2 = st.columns(2)
                with col1:
                    matter_number = st.text_input("Matter Number", placeholder="2024-001")
                    title = st.text_input("Matter Title", placeholder="Smith v. Jones")
                
                with col2:
                    matter_type = st.selectbox("Matter Type", ["Contract", "Will", "Deed", "Litigation", "Other"])
                    county = st.text_input("County", placeholder="Cook")
                
                description = st.text_area("Description")
                case_caption = st.text_area("Case Caption (for litigation)")
                
                submit = st.form_submit_button("Add Matter")
                
                if submit:
                    if not matter_number or not title:
                        st.error("Matter Number and Title are required")
                        return
                    
                    # Check if matter number exists
                    cur = db.cursor()
                    cur.execute("SELECT * FROM matters WHERE matter_number = ?", (matter_number,))
                    if cur.fetchone():
                        st.error("Matter with this number already exists")
                        return
                    
                    matter_id = Matter.create(db, client_id, matter_number, title, matter_type, county, description, case_caption)
                    
                    log_action(
                        db, st.session_state.user_id,
                        action="create_matter",
                        entity_type="Matter",
                        entity_id=matter_id,
                        description=f"Created new matter: {title}"
                    )
                    
                    st.success(f"✅ Matter '{title}' created successfully!")
                    st.rerun()
