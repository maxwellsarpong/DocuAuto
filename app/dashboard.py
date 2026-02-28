"""
DocuAuto - Legal Document Automation Dashboard
Main application entry point
"""
import streamlit as st
from streamlit_option_menu import option_menu
import sys
from pathlib import Path
import logging

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import APP_NAME, APP_VERSION, FIRM_NAME
from database.session import initialize_database, get_database
from database.models import User
from utils.auth import init_session_state, require_login, login_user
from utils.security import hash_password
from modules import templates, document_generation, client_matter, admin

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title=f"{APP_NAME} - {FIRM_NAME}",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
initialize_database()
db = get_database()

# Initialize session state
init_session_state()

# CSS Styling
st.markdown("""
    <style>
    .header {
        background: linear-gradient(135deg, #003366 0%, #0066CC 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin-bottom: 20px;
    }
    .sidebar-title {
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 20px;
    }
    .user-info {
        background-color: #f0f0f0;
        padding: 10px;
        border-radius: 5px;
        margin-bottom: 10px;
    }

    /* Sidebar hover / focus enhancements */
    section[data-testid="stSidebar"] a,
    section[data-testid="stSidebar"] li a,
    section[data-testid="stSidebar"] button,
    section[data-testid="stSidebar"] .stButton>button,
    section[data-testid="stSidebar"] .option-menu {
        transition: background-color 0.18s ease, transform 0.12s ease, color 0.18s ease;
        cursor: pointer;
    }

    section[data-testid="stSidebar"] a:hover,
    section[data-testid="stSidebar"] li a:hover,
    section[data-testid="stSidebar"] button:hover,
    section[data-testid="stSidebar"] .stButton>button:hover,
    section[data-testid="stSidebar"] .option-menu:hover {
        background-color: rgba(0,102,204,0.08) !important;
        color: #003366 !important;
        transform: translateX(4px);
        border-radius: 6px;
    }

    /* Slight focus styling for keyboard navigation */
    section[data-testid="stSidebar"] a:focus,
    section[data-testid="stSidebar"] button:focus,
    section[data-testid="stSidebar"] .stButton>button:focus {
        outline: 2px solid rgba(0,102,204,0.18);
        outline-offset: 2px;
    }

    /* Navigation flash (brief highlight when routing from quick actions) */
    .nav-flash {
        animation: navFly 1.0s ease-out;
        padding: 10px 12px;
        border-radius: 8px;
        margin-bottom: 12px;
        background: linear-gradient(90deg, rgba(255,245,215,0.95), rgba(255,250,230,0.9));
        border: 1px solid rgba(255,200,0,0.9);
        color: #003366;
        font-weight: 600;
    }

    /* Pulse animation for sidebar item */
    .pulse {
        animation: pulse 1.2s ease-out;
        border-radius: 6px !important;
    }

    @keyframes pulse {
        0% { transform: scale(1); box-shadow: 0 0 0 rgba(0,102,204,0); }
        40% { transform: scale(1.02); box-shadow: 0 8px 24px rgba(0,102,204,0.22); }
        100% { transform: scale(1); box-shadow: 0 0 0 rgba(0,102,204,0); }
    }

    @keyframes navFly {
        0% { transform: translateY(-6px); box-shadow: 0 0 0 rgba(255,200,0,0); opacity: 0; }
        30% { transform: translateY(0); box-shadow: 0 6px 18px rgba(255,200,0,0.35); opacity: 1; }
        100% { transform: translateY(0); box-shadow: 0 0 0 rgba(255,200,0,0); opacity: 1; }
    }
    </style>
""", unsafe_allow_html=True)


def _nav_and_flash(menu: str):
    """Request navigation to a sidebar menu and trigger a brief flash (safe for callbacks).

    We set a pending flag (`pending_menu`) instead of directly changing the widget-backed
    session key, because Streamlit forbids changing widget-backed session keys after the
    widget has been instantiated. The pending flag will be applied on the next rerun
    before the option menu widget is created.
    """
    try:
        st.session_state.pending_menu = menu
        st.session_state.nav_flash = menu
        # Trigger a rerun so the pending menu is applied before widgets render
        st.experimental_rerun()
    except Exception as e:
        # Best-effort fallback: set a pending flag when possible
        # Log the first attempt failure (e.g., rerun issues in certain contexts)
        logger.debug(f"Failed to trigger rerun for nav_and_flash with menu '{menu}': {e}. Attempting direct session state update.")
        try:
            st.session_state.pending_menu = menu
            st.session_state.nav_flash = menu
        except Exception as e_inner:
            # cannot set session state in this runtime context; log and skip as intended by original 'pass'
            logger.error(f"Failed to set session state for nav_and_flash in fallback for menu '{menu}': {e_inner}", exc_info=False)


def show_login_page():
    """Display login page"""
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        st.markdown(f"""
            <div class="header" style="text-align: center;">
                <h1>📋 {APP_NAME}</h1>
                <p>Legal Document Automation for {FIRM_NAME}</p>
            </div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form"):
            st.write("### Login")
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            submit = st.form_submit_button("🔓 Login", use_container_width=True)
            
            if submit:
                if not username or not password:
                    st.error("Please enter both username and password")
                else:
                    user = login_user(username, password, db)
                    
                    if user:
                        # Try dict-style (sqlite3.Row) first, fallback to attribute access
                        try:
                            st.session_state.user_id = user['id']
                            st.session_state.username = user['username']
                            st.session_state.user_role = user['role']
                            st.session_state.user_email = user['email']
                            st.session_state.user_name = user['full_name']
                        except Exception:
                            st.session_state.user_id = getattr(user, 'id', None)
                            st.session_state.username = getattr(user, 'username', None)
                            st.session_state.user_role = getattr(user, 'role', None)
                            st.session_state.user_email = getattr(user, 'email', None)
                            st.session_state.user_name = getattr(user, 'full_name', None)
                        
                        st.success(f"✅ Welcome back, {st.session_state.user_name}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
        
        st.divider()
        st.info("Demo Credentials:\n- Username: `admin`\n- Password: `admin`")


def show_dashboard():
    """Display main dashboard"""
    # Header
    st.markdown(f"""
        <div class="header">
            <h1>📋 {APP_NAME}</h1>
            <p style="font-size: 14px;">v{APP_VERSION} | {FIRM_NAME}</p>
        </div>
    """, unsafe_allow_html=True)

    # Show a brief navigation flash if requested (set by quick-action buttons)
    if st.session_state.get('nav_flash') and st.session_state.get('main_menu_selected') == st.session_state.get('nav_flash'):
        st.markdown(f"<div class=\"nav-flash\">Navigated to {st.session_state.main_menu_selected}</div>", unsafe_allow_html=True)

        # Inject a small script that locates the sidebar menu item by text and applies the pulse class briefly
        target = st.session_state.main_menu_selected.replace('"', '\\"')
        js = f"""
        <script>
        (function() {{
            const targetText = "{st.session_state.main_menu_selected}".trim().toLowerCase();
            function normalize(s) {{ return s.replace(/\n|\r/gi, ' ').trim().toLowerCase(); }}
            // Query likely sidebar elements
            const candidates = Array.from(document.querySelectorAll('section[data-testid="stSidebar"] a, section[data-testid="stSidebar"] li, section[data-testid="stSidebar"] button'));
            let found = null;
            for (const el of candidates) {{
                const txt = normalize(el.innerText || el.textContent || '');
                if (txt && txt.includes(targetText)) {{ found = el; break; }}
            }}
            if (found) {{
                found.classList.add('pulse');
                setTimeout(() => found.classList.remove('pulse'), 1400);
                // Also ensure element is visible (scroll if needed)
                found.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
            }}
        }})();
        </script>
        """
        st.markdown(js, unsafe_allow_html=True)

        # clear flag so it only shows once
        st.session_state.nav_flash = None
    
    # Apply any pending nav requests BEFORE rendering the sidebar widgets
    if st.session_state.get('pending_menu'):
        # Move pending into the actual selection key (allowed before widget instantiation)
        st.session_state.main_menu_selected = st.session_state.pop('pending_menu')

    # Sidebar navigation
    with st.sidebar:
        st.markdown(f"""
            <div class="user-info">
                <p><strong>{st.session_state.user_name}</strong></p>
                <p style="font-size: 12px; color: #666;">@{st.session_state.username} | {st.session_state.user_role}</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Role-based menu
        menu_items = ["Home"]
        menu_icons = ["house"]
        
        # Documents section
        menu_items.extend(["Generate Document", "View Documents"])
        menu_icons.extend(["file-earmark-plus", "folder"])
        
        # Management section (for paralegal and above)
        if st.session_state.user_role in ["paralegal", "attorney", "admin"]:
            menu_items.extend(["Templates", "Clients", "Matters"])
            menu_icons.extend(["bookmark", "people", "briefcase"])
        
        # Admin section (admin only)
        if st.session_state.user_role == "admin":
            menu_items.extend(["Users", "Audit Log", "Settings"])
            menu_icons.extend(["shield-lock", "clock-history", "gear"])
        
        # Logout
        menu_items.append("Logout")
        menu_icons.append("box-arrow-right")
        
        # Keep selection in session state so quick-action buttons can route to menu items
        if 'main_menu_selected' not in st.session_state:
            st.session_state.main_menu_selected = menu_items[0]

        selected = option_menu(
            "Main Menu",
            menu_items,
            icons=menu_icons,
            menu_icon="cast",
            default_index=menu_items.index(st.session_state.main_menu_selected) if st.session_state.main_menu_selected in menu_items else 0,
            key='main_menu_selected'
        )

        # Ensure local `selected` reflects the authoritative session state (applies when navigation
        # was requested by quick-action buttons setting `pending_menu` prior to widget creation)
        if 'main_menu_selected' in st.session_state:
            selected = st.session_state.main_menu_selected
        
        st.divider()
        st.caption(f"LoggedIn: {st.session_state.username}")
    
    # Route to pages based on selection
    if selected == "Home":
        show_home_page(db)
    
    elif selected == "Generate Document":
        document_generation.generate_document_workflow(db)
    
    elif selected == "View Documents":
        document_generation.view_generated_documents(db)
    
    elif selected == "Templates":
        tab1, tab2, tab3 = st.tabs(["Upload Template", "Template Library", "Configure Forms"])
        
        with tab1:
            templates.upload_template(db, st.session_state.user_id)
        
        with tab2:
            templates.view_templates(db)
        
        with tab3:
            template_rows = templates.Template.get_all(db)
            if template_rows:
                names = [t['name'] for t in template_rows]
                selected_template = st.selectbox("Select Template", names)
                template_row = next(t for t in template_rows if t['name'] == selected_template)
                templates.configure_intake_form(db, template_row['id'])
            else:
                st.info("No templates available")
    
    elif selected == "Clients":
        client_matter.manage_clients(db)
    
    elif selected == "Matters":
        client_matter.manage_matters(db)
    
    elif selected == "Users":
        admin.manage_users(db)
    
    elif selected == "Audit Log":
        admin.view_audit_logs(db)
    
    elif selected == "Settings":
        admin.manage_branding(db)
    
    elif selected == "Logout":
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.user_role = None
        st.session_state.user_email = None
        st.session_state.user_name = None
        st.success("✅ Logged out successfully!")
        st.rerun()


def show_home_page(db):
    """Display home page dashboard"""
    st.header("📊 Dashboard")
    
    # Statistics
    from database.models import Client, Matter, GeneratedDocument, Template
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM clients WHERE is_active = 1")
        client_count = cursor.fetchone()[0]
        st.metric("👥 Active Clients", client_count)
    
    with col2:
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM matters WHERE status = 'active'")
        matter_count = cursor.fetchone()[0]
        st.metric("📋 Active Matters", matter_count)
    
    with col3:
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM templates WHERE is_active = 1")
        template_count = cursor.fetchone()[0]
        st.metric("📚 Templates", template_count)
    
    with col4:
        cursor = db.cursor()
        cursor.execute("SELECT COUNT(*) FROM generated_documents WHERE status = 'generated'")
        doc_count = cursor.fetchone()[0]
        st.metric("📄 Generated Docs", doc_count)
    
    st.divider()
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)

    ''''''
    with col1:
        st.button("📋 Generate Document", use_container_width=True, on_click=_nav_and_flash, args=("Generate Document",))
    
    with col2:
        st.button("👥 Add Client", use_container_width=True, on_click=_nav_and_flash, args=("Clients",))
    
    with col3:
        st.button("📄 View Templates", use_container_width=True, on_click=_nav_and_flash, args=("Templates",))
    
    with col4:
        if st.button("📊 View Reports", use_container_width=True):
            st.info("Admin only feature")
    
    st.divider()
    
    # Recent activities
    st.subheader("📝 Recent Activities")
    
    from utils.audit import format_audit_log, get_audit_logs, get_user_display
    
    recent_logs = get_audit_logs(db, days=365)
    recent_logs = recent_logs[:10] if recent_logs else []
    
    if recent_logs:
        for log in recent_logs:
            formatted = format_audit_log(log)
            user_display = get_user_display(db, formatted.get('user_id'))
            st.write(f"**{formatted['timestamp']}** - {user_display} - {formatted['action']}: {formatted['description']}")
    else:
        st.info("No recent activities")


# Main app flow
if st.session_state.user_id is None:
    show_login_page()
else:
    show_dashboard()

# Close database session
db.close()