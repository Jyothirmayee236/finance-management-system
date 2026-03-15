"""
Database service for handling all database operations
"""
import psycopg2
import psycopg2.extras
from app.config import Config

def get_db_connection():
    """Create a database connection"""
    conn = psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD
    )
    return conn

def execute_query(query, params=None, fetch=True):
    """Execute a query and return results"""
    conn = None
    cur = None
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        cur.execute(query, params)
        
        if fetch:
            result = cur.fetchall()
        else:
            conn.commit()
            result = None
            
        return result
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def check_employee_exists(employee_id):
    """Check if an employee already exists"""
    query = "SELECT * FROM employees WHERE employee_id = %s"
    result = execute_query(query, (employee_id,))
    return result[0] if result else None

def insert_employee(data):
    """Insert a new employee"""
    query = """
        INSERT INTO employees 
        (employee_id, name, designation, section, mobile, email) 
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING employee_id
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
    print(f"📝 Params: {params}")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        result = cur.fetchone()
        print(f"✅ Employee inserted successfully with ID: {result[0] if result else 'None'}")
        return result[0] if result else None
    except Exception as e:
        print(f"❌ Error in insert_employee: {e}")
        if conn:
            conn.rollback()
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def insert_proceeding(data):
    """Insert a new proceeding"""
    query = """
        INSERT INTO proceedings 
        (employee_id, proceeding_date, proceeding_no, account_name, 
         account_number, payment_mode, amount, drawn_date, purpose, 
         settlement_date, status) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """
    params = (
        data.get('employee_id'),
        data.get('proceeding_date') or None,
        data.get('proceeding_no'),
        data.get('account_name'),
        data.get('account_number'),
        data.get('payment_mode'),
        data.get('amount') if data.get('amount') else None,
        data.get('drawn_date') or None,
        data.get('purpose'),
        data.get('settlement_date') or None,
        data.get('status', 'Open')
    )
    
    print(f"🔍 Attempting to insert proceeding for employee: {data.get('employee_id')}")
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        result = cur.fetchone()
        print(f"✅ Proceeding inserted successfully with ID: {result[0] if result else 'None'}")
        return result[0] if result else None
    except Exception as e:
        print(f"❌ Error in insert_proceeding: {e}")
        if conn:
            conn.rollback()
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def get_all_employees():
    """Get all employees with their proceedings"""
    query = """
        SELECT 
            e.*,
            json_agg(
                json_build_object(
                    'id', p.id,
                    'proceeding_date', p.proceeding_date,
                    'proceeding_no', p.proceeding_no,
                    'account_name', p.account_name,
                    'account_number', p.account_number,
                    'payment_mode', p.payment_mode,
                    'amount', p.amount,
                    'drawn_date', p.drawn_date,
                    'purpose', p.purpose,
                    'settlement_date', p.settlement_date,
                    'status', p.status
                ) ORDER BY p.proceeding_date DESC
            ) FILTER (WHERE p.id IS NOT NULL) as proceedings
        FROM employees e
        LEFT JOIN proceedings p ON e.employee_id = p.employee_id
        GROUP BY e.employee_id
        ORDER BY e.employee_id
    """
    return execute_query(query)

def get_employee_by_id(employee_id):
    """Get a specific employee by ID"""
    query = "SELECT * FROM employees WHERE employee_id = %s"
    result = execute_query(query, (employee_id,))
    return result[0] if result else None

def get_proceedings_by_employee(employee_id):
    """Get all proceedings for a specific employee"""
    query = """
        SELECT * FROM proceedings 
        WHERE employee_id = %s 
        ORDER BY proceeding_date DESC
    """
    return execute_query(query, (employee_id,))