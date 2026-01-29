"""
Database session management for DocuAuto
SQLite-based for Python 3.14 compatibility
"""
from database.models import init_db, get_db

def initialize_database():
    """Initialize database on app startup"""
    try:
        init_db()
        print("✓ Database initialized successfully")
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        raise

def get_database():
    """Get database connection"""
    return get_db()

