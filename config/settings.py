"""
Configuration settings for DocuAuto application
"""
import os
from pathlib import Path

# App Settings
APP_NAME = "DocuAuto"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "documents" / "templates"
GENERATED_DIR = BASE_DIR / "documents" / "generated"
UPLOADS_DIR = BASE_DIR / "documents" / "uploads"

# Create directories if they don't exist
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///docuauto.db")
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "dev-key-change-in-production")

# File Upload Limits
MAX_UPLOAD_SIZE_MB = 50
ALLOWED_TEMPLATE_FORMATS = [".docx", ".pdf"]
ALLOWED_DOCUMENT_TYPES = ["DOCX", "PDF", "BOTH"]

# Email Configuration
EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "smtp")  # smtp, sendgrid, aws_ses
SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@lawfirm.com")

# E-Signature Integration
DOCUSIGN_ENABLED = os.getenv("DOCUSIGN_ENABLED", "False").lower() == "true"
DOCUSIGN_CLIENT_ID = os.getenv("DOCUSIGN_CLIENT_ID", "")
DOCUSIGN_CLIENT_SECRET = os.getenv("DOCUSIGN_CLIENT_SECRET", "")
DOCUSIGN_BASE_URL = os.getenv("DOCUSIGN_BASE_URL", "https://demo.docusign.net")

# Role Permissions
ROLES = {
    "admin": ["view_all", "manage_templates", "manage_users", "view_audit_log", "generate_documents", "manage_settings"],
    "attorney": ["view_all", "manage_templates", "generate_documents", "view_audit_log"],
    "paralegal": ["view_own", "generate_documents", "manage_templates"],
    "staff": ["view_own", "generate_documents"],
}

# Branding
FIRM_NAME = os.getenv("FIRM_NAME", "Your Law Firm")
FIRM_ADDRESS = os.getenv("FIRM_ADDRESS", "Ablekuma, Accra - Ghana")
FIRM_PHONE = os.getenv("FIRM_PHONE", "+233 24 990 8178")
FIRM_EMAIL = os.getenv("FIRM_EMAIL", "info@lawfirm.com")
FIRM_WEBSITE = os.getenv("FIRM_WEBSITE", "www.lawfirm.com")
LOGO_PATH = os.getenv("LOGO_PATH", "")

# Audit Log
AUDIT_LOG_RETENTION_DAYS = 365
