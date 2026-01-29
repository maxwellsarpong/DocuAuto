"""
Audit logging utilities
"""
from datetime import datetime, timedelta
from config.settings import AUDIT_LOG_RETENTION_DAYS
import json
from database.models import User
from typing import Optional

# Simple in-memory user display cache to avoid repeated DB lookups during UI rendering
_user_cache: dict[int, str] = {}

def get_user_display(db, user_id: Optional[int]) -> str:
    """Return full name (preferred) or username for a user_id. Uses a small in-memory cache."""
    if not user_id:
        return "System"
    if user_id in _user_cache:
        return _user_cache[user_id]
    try:
        user = User.get_by_id(db, user_id)
        if user:
            display = user.get('full_name') or user.get('username') or f"User {user_id}"
        else:
            display = f"User {user_id}"
    except Exception:
        display = f"User {user_id}"
    _user_cache[user_id] = display
    return display


def log_action(db, user_id: int, action: str, entity_type: str = None, entity_id: int = None, 
               description: str = None, changes: dict = None, ip_address: str = None, user_agent: str = None):
    """Log an action to audit log"""
    try:
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO audit_logs (user_id, action, entity_type, entity_id, description, changes, ip_address, user_agent, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, action, entity_type, entity_id, description, 
              json.dumps(changes) if changes else None, ip_address, user_agent, datetime.utcnow()))
        db.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Error logging action: {e}")
        db.rollback()
        return None


def get_audit_logs(db, days: int = 30, user_id: int = None, action: str = None):
    """Retrieve audit logs with optional filters"""
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        query = 'SELECT * FROM audit_logs WHERE created_at >= ?'
        params = [cutoff_date]
        
        if user_id:
            query += ' AND user_id = ?'
            params.append(user_id)
        if action:
            query += ' AND action = ?'
            params.append(action)
        
        query += ' ORDER BY created_at DESC'
        cursor = db.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    except Exception as e:
        print(f"Error retrieving audit logs: {e}")
        return []


def cleanup_old_audit_logs(db):
    """Delete audit logs older than retention period"""
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=AUDIT_LOG_RETENTION_DAYS)
        cursor = db.cursor()
        cursor.execute('DELETE FROM audit_logs WHERE created_at < ?', (cutoff_date,))
        db.commit()
        return True
    except Exception as e:
        print(f"Error cleaning up audit logs: {e}")
        db.rollback()
        return False


def format_audit_log(log) -> dict:
    """Format audit log for display (readable timestamp)."""
    # Extract raw timestamp (may be sqlite3.Row or tuple)
    raw_ts = log['created_at'] if isinstance(log, dict) else log[9]

    # Normalize to datetime when possible and format
    ts = raw_ts
    if isinstance(raw_ts, str):
        try:
            ts = datetime.fromisoformat(raw_ts)
        except Exception:
            try:
                # Fallback for common SQLite timestamp formats
                ts = datetime.strptime(raw_ts, "%Y-%m-%d %H:%M:%S.%f")
            except Exception:
                ts = raw_ts

    timestamp_str = ts.strftime("%Y-%m-%d %H:%M:%S UTC") if isinstance(ts, datetime) else str(ts)

    return {
        "timestamp": timestamp_str,
        "user_id": (log['user_id'] if isinstance(log, dict) else log[1]) if (isinstance(log, dict) or len(log) > 1) else None,
        "action": log['action'] if isinstance(log, dict) else log[2],
        "entity_type": log['entity_type'] if isinstance(log, dict) else log[3],
        "entity_id": log['entity_id'] if isinstance(log, dict) else log[4],
        "description": log['description'] if isinstance(log, dict) else log[5],
        "ip_address": (log['ip_address'] if isinstance(log, dict) else log[7]) or "N/A",
    }


def clear_user_cache():
    """Clear the in-memory user display cache (useful after user updates)."""
    _user_cache.clear()

