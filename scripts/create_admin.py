"""
Script to create initial admin user
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services import database_service
from werkzeug.security import generate_password_hash

def create_admin():
    """Create default admin user"""
    username = input("Enter admin username (default: admin): ").strip() or "admin"
    password = input("Enter admin password: ").strip()
    if not password:
        print("Password cannot be empty")
        return
    
    name = input("Enter admin name: ").strip() or "Administrator"
    email = input("Enter admin email: ").strip() or "admin@rguktn.ac.in"
    
    # Hash password
    hashed_password = generate_password_hash(password)
    
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        # Check if user already exists
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        if cur.fetchone():
            print(f"User '{username}' already exists!")
            confirm = input("Do you want to update password? (yes/no): ").lower()
            if confirm in ['yes', 'y']:
                cur.execute("""
                    UPDATE users SET password = %s, name = %s, email = %s 
                    WHERE username = %s
                """, (hashed_password, name, email, username))
                print(f"✅ Password updated for '{username}'")
        else:
            # Insert admin user
            cur.execute("""
                INSERT INTO users (username, password, role, name, email)
                VALUES (%s, %s, 'admin', %s, %s)
            """, (username, hashed_password, name, email))
            print(f"✅ Admin user '{username}' created successfully!")
        
        conn.commit()
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    create_admin()