"""
Database models for DocuAuto - Simplified for Python 3.14 compatibility
Using SQLite directly instead of SQLAlchemy ORM
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path

# Database file path
DB_FILE = Path(__file__).parent.parent / "docuauto.db"

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_FILE))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with all tables"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            full_name TEXT,
            hashed_password TEXT NOT NULL,
            role TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Clients table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            address TEXT,
            city TEXT,
            state TEXT,
            zip_code TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Matters table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS matters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            matter_number TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            case_caption TEXT,
            county TEXT,
            matter_type TEXT,
            status TEXT DEFAULT 'active',
            intake_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
    ''')
    
    # Templates table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            file_path TEXT NOT NULL,
            file_format TEXT,
            merge_fields TEXT,
            intake_form_config TEXT,
            category TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_by_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by_id) REFERENCES users(id)
        )
    ''')
    
    # Generated documents table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS generated_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            template_id INTEGER NOT NULL,
            matter_id INTEGER NOT NULL,
            client_id INTEGER NOT NULL,
            created_by_id INTEGER NOT NULL,
            file_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_format TEXT,
            version INTEGER DEFAULT 1,
            status TEXT DEFAULT 'generated',
            merge_data TEXT,
            esign_status TEXT,
            esign_envelope_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (template_id) REFERENCES templates(id),
            FOREIGN KEY (matter_id) REFERENCES matters(id),
            FOREIGN KEY (client_id) REFERENCES clients(id),
            FOREIGN KEY (created_by_id) REFERENCES users(id)
        )
    ''')
    
    # Audit log table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            entity_type TEXT,
            entity_id INTEGER,
            description TEXT,
            changes TEXT,
            ip_address TEXT,
            user_agent TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Branding settings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS branding_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            firm_name TEXT,
            firm_address TEXT,
            firm_phone TEXT,
            firm_email TEXT,
            firm_website TEXT,
            logo_path TEXT,
            letterhead_path TEXT,
            footer_text TEXT,
            primary_color TEXT,
            secondary_color TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

class User:
    @staticmethod
    def create(db, username, email, full_name, hashed_password, role):
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO users (username, email, full_name, hashed_password, role, is_active)
            VALUES (?, ?, ?, ?, ?, 1)
        ''', (username, email, full_name, hashed_password, role))
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_username(db, username):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchone()
    
    @staticmethod
    def get_by_id(db, user_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchone()

class Client:
    @staticmethod
    def create(db, name, email, phone, address, city, state, zip_code):
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO clients (name, email, phone, address, city, state, zip_code, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1)
        ''', (name, email, phone, address, city, state, zip_code))
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_all(db):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clients WHERE is_active = 1') # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(db, client_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clients WHERE id = ?', (client_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchone()

class Matter:
    @staticmethod
    def create(db, client_id, matter_number, title, matter_type, county, description='', case_caption=''):
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO matters (client_id, matter_number, title, matter_type, county, description, case_caption, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'active')
        ''', (client_id, matter_number, title, matter_type, county, description, case_caption))
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_client(db, client_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM matters WHERE client_id = ? AND status = "active"', (client_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(db, matter_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM matters WHERE id = ?', (matter_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchone()

class Template:
    @staticmethod
    def create(db, name, description, file_path, file_format, merge_fields, category, created_by_id):
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO templates (name, description, file_path, file_format, merge_fields, category, created_by_id, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1)
        ''', (name, description, file_path, file_format, json.dumps(merge_fields), category, created_by_id))
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_all(db):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM templates WHERE is_active = 1') # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(db, template_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM templates WHERE id = ?', (template_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchone()


class GeneratedDocument:
    @staticmethod
    def create(db, template_id, matter_id, client_id, created_by_id, file_name, file_path, file_format, merge_data=None, esign_status=None, esign_envelope_id=None, status='generated', version=1):
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO generated_documents (
                template_id, matter_id, client_id, created_by_id, file_name, file_path, file_format, version, status, merge_data, esign_status, esign_envelope_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            template_id, matter_id, client_id, created_by_id, file_name, file_path, file_format, version, status,
            json.dumps(merge_data) if merge_data else None, esign_status, esign_envelope_id
        ))
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_id(db, doc_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM generated_documents WHERE id = ?', (doc_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchone()
    
    @staticmethod
    def get_by_matter(db, matter_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM generated_documents WHERE matter_id = ?', (matter_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchall()
    
    @staticmethod
    def get_by_client(db, client_id):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM generated_documents WHERE client_id = ?', (client_id,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchall()
    
    @staticmethod
    def list_recent(db, limit=50):
        cursor = db.cursor()
        cursor.execute('SELECT * FROM generated_documents ORDER BY created_at DESC LIMIT ?', (limit,)) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        return cursor.fetchall()
    
    @staticmethod
    def update_status(db, doc_id, status=None, esign_envelope_id=None, esign_status=None):
        cursor = db.cursor()
        updates = []
        params = []
        if status is not None:
            updates.append('status = ?')
            params.append(status)
        if esign_envelope_id is not None:
            updates.append('esign_envelope_id = ?')
            params.append(esign_envelope_id)
        if esign_status is not None:
            updates.append('esign_status = ?')
            params.append(esign_status)
        if not updates:
            return False
        params.append(doc_id)
        query = f"UPDATE generated_documents SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        cursor.execute(query, params) # [SECURITY] Use parameterized queries # [SECURITY] Use parameterized queries
        db.commit()
        return True
