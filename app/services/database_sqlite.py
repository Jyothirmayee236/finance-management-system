"""
SQLite Database Service for Finance Management System
"""
import sqlite3
import os
from flask import g
from app.config import Config

DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'finance.db')

def init_db():
    """Create tables if they don't exist"""
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    
    # Create employees table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            designation TEXT,
            section TEXT,
            mobile TEXT,
            email TEXT
        )
    ''')
    
    # Create proceedings table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS proceedings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT,
            proceeding_date TEXT,
            proceeding_no TEXT,
            account_name TEXT,
            account_number TEXT,
            payment_mode TEXT,
            amount REAL,
            drawn_date TEXT,
            purpose TEXT,
            settlement_date TEXT,
            status TEXT CHECK(status IN ('Open', 'Closed', 'Verification')),
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
        )
    ''')
    
    # Create users table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            name TEXT,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Database tables created/verified")

    
def get_db_connection():
    """Get a database connection (compatibility with old code)"""
    import sqlite3
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def execute_query_dict(query, params=None):
    """Execute query and return results as list of dicts"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    try:
        if params:
            cur.execute(query, params)
        else:
            cur.execute(query)
        
        result = cur.fetchall()
        return [dict(row) for row in result]
    finally:
        cur.close()
        conn.close()

def get_employee_count():
    """Get total number of employees"""
    query = "SELECT COUNT(*) as count FROM employees"
    result = execute_query(query)
    return result[0]['count'] if result else 0

def get_proceedings_count():
    """Get total number of proceedings"""
    query = "SELECT COUNT(*) as count FROM proceedings"
    result = execute_query(query)
    return result[0]['count'] if result else 0

def get_counts_by_status():
    """Get counts of proceedings by status"""
    query = """
        SELECT 
            SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END) as open_count,
            SUM(CASE WHEN status = 'Closed' THEN 1 ELSE 0 END) as closed_count,
            SUM(CASE WHEN status = 'Verification' THEN 1 ELSE 0 END) as verification_count
        FROM proceedings
    """
    result = execute_query(query)
    if result and result[0]:
        return {
            'open_count': result[0]['open_count'] or 0,
            'closed_count': result[0]['closed_count'] or 0,
            'verification_count': result[0]['verification_count'] or 0
        }
    return {'open_count': 0, 'closed_count': 0, 'verification_count': 0}


def get_db():
    """Get a database connection"""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE_PATH)
        db.row_factory = sqlite3.Row  # This allows accessing columns by name
    return db

def close_db(e=None):
    """Close the database connection"""
    db = g.pop('_database', None)
    if db is not None:
        db.close()

def execute_query(query, params=None, fetch=True):
    """Execute a query and return results"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    try:
        if params:
            cur.execute(query, params)
        else:
            cur.execute(query)
        
        if fetch:
            result = cur.fetchall()
            # Convert to list of dicts for easier use
            result = [dict(row) for row in result]
        else:
            conn.commit()
            result = None
            
        return result
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

def check_employee_exists(employee_id):
    """Check if an employee already exists"""
    query = "SELECT * FROM employees WHERE employee_id = ?"
    result = execute_query(query, (employee_id,))
    return result[0] if result else None

def insert_employee(data):
    """Insert a new employee"""
    query = """
        INSERT INTO employees 
        (employee_id, name, designation, section, mobile, email) 
        VALUES (?, ?, ?, ?, ?, ?)
    """
    params = (
        data.get('employee_id'),
        data.get('name'),
        data.get('designation'),
        data.get('section'),
        data.get('mobile'),
        data.get('email')
    )
    
    print(f"🔍 Attempting to insert employee: {data.get('employee_id')}")
    
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        employee_id = data.get('employee_id')
        print(f"✅ Employee inserted successfully: {employee_id}")
        return employee_id
    except Exception as e:
        print(f"❌ Error in insert_employee: {e}")
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

def insert_proceeding(data):
    """Insert a new proceeding"""
    query = """
        INSERT INTO proceedings 
        (employee_id, proceeding_date, proceeding_no, account_name, 
         account_number, payment_mode, amount, drawn_date, purpose, 
         settlement_date, status) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    params = (
        data.get('employee_id'),
        data.get('proceeding_date'),
        data.get('proceeding_no'),
        data.get('account_name'),
        data.get('account_number'),
        data.get('payment_mode'),
        data.get('amount'),
        data.get('drawn_date'),
        data.get('purpose'),
        data.get('settlement_date'),
        data.get('status', 'Open')
    )
    
    print(f"🔍 Attempting to insert proceeding for employee: {data.get('employee_id')}")
    
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        proceeding_id = cur.lastrowid
        print(f"✅ Proceeding inserted successfully with ID: {proceeding_id}")
        return proceeding_id
    except Exception as e:
        print(f"❌ Error in insert_proceeding: {e}")
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

def get_all_employees():
    """Get all employees"""
    query = "SELECT * FROM employees ORDER BY employee_id"
    employees = execute_query(query)
    return employees

def get_proceedings_by_employee(employee_id):
    """Get all proceedings for a specific employee"""
    query = """
        SELECT * FROM proceedings 
        WHERE employee_id = ? 
        ORDER BY proceeding_date DESC
    """
    return execute_query(query, (employee_id,))

def get_employee_by_id(employee_id):
    """Get a specific employee by ID"""
    query = "SELECT * FROM employees WHERE employee_id = ?"
    result = execute_query(query, (employee_id,))
    return result[0] if result else None

def init_db():
    """Create tables if they don't exist"""
    conn = sqlite3.connect(DATABASE_PATH)
    cur = conn.cursor()
    
    # Create employees table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            designation TEXT,
            section TEXT,
            mobile TEXT,
            email TEXT
        )
    ''')
    
    # Create proceedings table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS proceedings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT,
            proceeding_date TEXT,
            proceeding_no TEXT,
            account_name TEXT,
            account_number TEXT,
            payment_mode TEXT,
            amount REAL,
            drawn_date TEXT,
            purpose TEXT,
            settlement_date TEXT,
            status TEXT CHECK(status IN ('Open', 'Closed', 'Verification')),
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Database tables created/verified")