"""
Setup and initialization script
Run this once to set up the database with demo data
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from database.session import initialize_database, get_database
from database.models import User, Client, Matter, Template
from utils.security import hash_password
from config.settings import TEMPLATES_DIR
from datetime import datetime

def init_demo_data():
    """Initialize database with demo data (SQLite)
    This uses the simplified sqlite helpers to insert records if they don't exist."""
    print("🔧 Initializing database...")
    initialize_database()

    db = get_database()

    # Create admin user
    print("👤 Ensuring admin user exists...")
    cur = db.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", ("admin",))
    if not cur.fetchone():
        uid = User.create(db, "admin", "admin@lawfirm.com", "System Administrator", hash_password("admin"), "admin")
        print(f"  ✅ Admin user created (username: admin, id={uid})")
    else:
        print("  ✅ Admin user already present")

    # Create demo users
    demo_users = [
        {"username": "attorney", "email": "attorney@lawfirm.com", "full_name": "Jane Attorney", "role": "attorney"},
        {"username": "paralegal", "email": "paralegal@lawfirm.com", "full_name": "John Paralegal", "role": "paralegal"},
        {"username": "staff", "email": "staff@lawfirm.com", "full_name": "Sarah Staff", "role": "staff"}
    ]

    for u in demo_users:
        cur.execute("SELECT * FROM users WHERE username = ?", (u["username"],))
        if not cur.fetchone():
            User.create(db, u["username"], u["email"], u["full_name"], hash_password("demo123"), u["role"])
            print(f"  ✅ Created user: {u['username']} (password: demo123)")

    # Create demo clients and matters
    print("\n👥 Creating demo clients and matters...")
    demo_clients = [
        {"name": "Acme Corporation", "email": "contact@acmecorp.com", "phone": "(555) 123-4567", "address": "123 Business Ave", "city": "New York", "state": "NY", "zip_code": "10001"},
        {"name": "Smith Family", "email": "smith@example.com", "phone": "(555) 234-5678", "address": "456 Home Lane", "city": "Chicago", "state": "IL", "zip_code": "60601"}
    ]

    for c in demo_clients:
        cur.execute("SELECT * FROM clients WHERE email = ?", (c["email"],))
        if not cur.fetchone():
            client_id = Client.create(db, c["name"], c["email"], c["phone"], c["address"], c["city"], c["state"], c["zip_code"])
            print(f"  ✅ Created client: {c['name']} (id={client_id})")

            # Create demo matters for each client
            Matter.create(db, client_id, f"{client_id}-2024-001", "Contract Review", "Contract", "Cook")
            Matter.create(db, client_id, f"{client_id}-2024-002", "Legal Advice", "Other", "Cook")
            print(f"    ✅ Created 2 matters for {c['name']}")

    print("\n✅ Database initialization complete!")
    print("\n📝 Demo Credentials:")
    print("  Admin:    admin / admin")
    print("  Attorney: attorney / demo123")
    print("  Paralegal: paralegal / demo123")
    print("  Staff:    staff / demo123")
    print("\n⚠️  NOTE: Change all passwords in production!")

    db.close()

if __name__ == "__main__":
    init_demo_data()
