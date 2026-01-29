"""
API and Developer Documentation
Internal APIs for extending DocuAuto
"""

# ==============================================================================
# DATABASE OPERATIONS
# ==============================================================================

# Get Database Session
from database.session import SessionLocal

db = SessionLocal()

# Query Users
from database.models import User
users = db.query(User).filter(User.is_active == True).all()

# Create New Client
from database.models import Client
client = Client(
    name="ABC Corporation",
    email="contact@abc.com",
    phone="(555) 123-4567",
    address="123 Main St",
    city="New York",
    state="NY",
    zip_code="10001"
)
db.add(client)
db.commit()

# ==============================================================================
# AUTHENTICATION & AUTHORIZATION
# ==============================================================================

from utils.auth import require_login, require_role, check_permission
from utils.security import hash_password, verify_password

# Check if user has permission
has_perm = check_permission("attorney", "generate_documents")

# Hash password
hashed = hash_password("mypassword")

# Verify password
is_valid = verify_password("mypassword", hashed)

# ==============================================================================
# DOCUMENT GENERATION
# ==============================================================================

from utils.document_generator import (
    generate_document_from_template,
    extract_merge_fields,
    add_signature_blocks
)

# Extract merge fields from template
fields = extract_merge_fields("documents/templates/agreement.docx")
# Returns: ['ClientName', 'Date', 'Amount', ...]

# Generate document
success = generate_document_from_template(
    template_path="documents/templates/contract.docx",
    merge_data={
        "ClientName": "John Doe",
        "Date": "2024-01-22",
        "Amount": "$50,000"
    },
    output_path="documents/generated/contract_final.docx",
    firm_info={
        "firm_name": "Smith & Associates",
        "firm_address": "123 Legal Ave",
        "firm_phone": "(555) 123-4567",
        "firm_email": "info@lawfirm.com"
    }
)

# ==============================================================================
# AUDIT LOGGING
# ==============================================================================

from utils.audit import log_action, get_audit_logs, format_audit_log

# Log an action
log_action(
    db=db,
    user_id=1,
    action="generate_document",
    entity_type="GeneratedDocument",
    entity_id=123,
    description="Generated contract for Johnson v. Smith",
    changes={
        "template_id": 5,
        "matter_id": 12,
        "format": "DOCX"
    },
    ip_address="192.168.1.100",
    user_agent="Mozilla/5.0..."
)

# Retrieve audit logs
logs = get_audit_logs(db, days=30, user_id=1, action="generate_document")

# Format for display
for log in logs:
    formatted = format_audit_log(log)
    print(f"{formatted['timestamp']} - {formatted['user']} - {formatted['action']}")

# ==============================================================================
# EMAIL INTEGRATION
# ==============================================================================

from utils.email_sender import send_email, create_document_delivery_email

# Send simple email
send_email(
    to_email="client@example.com",
    subject="Your Document is Ready",
    body="<p>Your legal document is attached.</p>"
)

# Send email with attachments
send_email(
    to_email="client@example.com",
    subject="Your Contract",
    body="<p>Please review the attached contract.</p>",
    attachments=[
        "documents/generated/contract.docx",
        "documents/generated/addendum.pdf"
    ]
)

# Create professional email template
body = create_document_delivery_email(
    recipient_name="John Doe",
    document_name="Operating Agreement",
    firm_name="Smith & Associates",
)

# ==============================================================================
# DOCUSIGN E-SIGNATURE
# ==============================================================================

from utils.docusign_integration import DocuSignIntegration, is_docusign_enabled

# Check if enabled
if is_docusign_enabled():
    # Initialize
    docusign = DocuSignIntegration()
    
    # Authenticate
    authenticated = docusign.authenticate(
        username="your-docusign-email@example.com",
        password="your-docusign-password"
    )
    
    # Send for signature
    result = docusign.send_for_signature(
        document_path="documents/generated/contract.docx",
        recipient_email="client@example.com",
        recipient_name="John Doe",
        subject="Please Sign This Contract",
        message="Please review and sign this contract"
    )
    
    if result["status"] == "sent":
        envelope_id = result["envelope_id"]
        
        # Check status
        status = docusign.get_envelope_status(envelope_id)
        print(status)

# ==============================================================================
# SECURITY & ENCRYPTION
# ==============================================================================

from utils.security import (
    encrypt_data,
    decrypt_data,
    hash_file,
    create_secure_token
)

# Encrypt sensitive data
encrypted = encrypt_data("123 Main Street")

# Decrypt
decrypted = decrypt_data(encrypted)

# Generate file hash
file_hash = hash_file("documents/generated/contract.docx")

# Create secure token
token = create_secure_token("user_123_document_456")

# ==============================================================================
# STREAMLIT UTILITIES
# ==============================================================================

import streamlit as st

# Initialize session state
if "user_id" not in st.session_state:
    st.session_state.user_id = None

# Create form
with st.form("my_form"):
    name = st.text_input("Name")
    submit = st.form_submit_button("Submit")

# Create tabs
tab1, tab2, tab3 = st.tabs(["Tab 1", "Tab 2", "Tab 3"])

with tab1:
    st.write("Content for tab 1")

# Create expander
with st.expander("Click to expand"):
    st.write("Hidden content")

# Create columns
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Metric 1", 100)

# ==============================================================================
# CREATING NEW MODULES
# ==============================================================================

# Template for new module:
"""
# modules/new_feature.py

import streamlit as st
from database.models import YourModel
from utils.auth import require_login
from utils.audit import log_action

def main_function(db):
    st.subheader("Feature Title")
    
    # Get logged in user
    user_id = require_login()
    
    # Render UI
    with st.form("feature_form"):
        field1 = st.text_input("Field 1")
        submit = st.form_submit_button("Submit")
        
        if submit:
            # Perform action
            model = YourModel(...)
            db.add(model)
            db.commit()
            
            # Log action
            log_action(
                db, user_id,
                action="perform_action",
                entity_type="YourModel",
                entity_id=model.id,
                description="Did something"
            )
            
            st.success("Action completed!")

# In dashboard.py
elif selected == "New Feature":
    from modules import new_feature
    new_feature.main_function(db)
"""

# ==============================================================================
# DATABASE QUERIES EXAMPLES
# ==============================================================================

from database.models import (
    User, Client, Matter, Template, 
    GeneratedDocument, AuditLog, BrandingSettings
)

# Get all active clients
active_clients = db.query(Client).filter(Client.is_active == True).all()

# Get specific client with matters
client = db.query(Client).filter(Client.id == 1).first()
matters = client.matters

# Get documents generated by user
user_docs = db.query(GeneratedDocument).filter(
    GeneratedDocument.created_by_id == user_id
).order_by(GeneratedDocument.created_at.desc()).all()

# Get documents for specific matter
matter_docs = db.query(GeneratedDocument).filter(
    GeneratedDocument.matter_id == matter_id
).all()

# Get recent audit logs
recent_logs = db.query(AuditLog).filter(
    AuditLog.action == "generate_document"
).order_by(AuditLog.created_at.desc()).limit(10).all()

# Count statistics
total_clients = db.query(Client).count()
active_matters = db.query(Matter).filter(Matter.status == "active").count()
total_documents = db.query(GeneratedDocument).count()

# ==============================================================================
# ERROR HANDLING PATTERNS
# ==============================================================================

try:
    # Attempt operation
    result = perform_operation()
    
except ValueError as e:
    st.error(f"Validation Error: {e}")
    
except Exception as e:
    st.error(f"An error occurred: {e}")
    db.rollback()
    
finally:
    db.close()

# ==============================================================================
# TESTING UTILITIES
# ==============================================================================

# Test database operations
def test_create_client():
    db = SessionLocal()
    
    client = Client(
        name="Test Client",
        email="test@example.com"
    )
    
    db.add(client)
    db.commit()
    
    assert client.id is not None
    db.close()

# ==============================================================================
# PERFORMANCE TIPS
# ==============================================================================

# Use lazy loading for relationships
matter = db.query(Matter).first()
# Access matter.client only when needed

# Use filters to reduce data
active_only = db.query(Client).filter(Client.is_active == True).all()

# Use limit for large queries
recent = db.query(GeneratedDocument).limit(100).all()

# Use count() for statistics
count = db.query(Client).count()

# Use order_by for sorting
sorted_docs = db.query(GeneratedDocument).order_by(
    GeneratedDocument.created_at.desc()
).all()

# ==============================================================================
# DEPLOYMENT CONSIDERATIONS
# ==============================================================================

# Environment variables to set for production:
# - DATABASE_URL: Use PostgreSQL instead of SQLite
# - ENCRYPTION_KEY: Strong, random key
# - SMTP_PASSWORD: Your email password
# - DOCUSIGN_CLIENT_SECRET: Your DocuSign secret
# - JWT_SECRET_KEY: For API tokens if adding REST API

# Security checklist:
# - Set DEBUG = False
# - Use HTTPS only
# - Enable CORS only for trusted domains
# - Implement rate limiting
# - Regular backups
# - Monitor audit logs
# - Keep dependencies updated

# ==============================================================================
# EXTENDING THE APPLICATION
# ==============================================================================

# To add a new feature:
# 1. Create data model in database/models.py
# 2. Create module in modules/new_feature.py
# 3. Add import and route in app/dashboard.py
# 4. Add menu item to sidebar navigation
# 5. Add audit logging for user actions
# 6. Add tests and documentation

# To add a new template field type:
# 1. Update intake form config in modules/templates.py
# 2. Add field rendering in modules/document_generation.py
# 3. Update database model if needed

# To add a new role:
# 1. Add to ROLES dict in config/settings.py
# 2. Define permissions
# 3. Update access checks in modules
# 4. Update user creation form

# ==============================================================================
