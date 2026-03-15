"""
Fixed Excel Import Script for Finance Proceeding Management System
Handles data type issues, date formatting, and missing values
"""
import pandas as pd
import psycopg2
import psycopg2.extras
from datetime import datetime
import os
import sys
import re

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import Config

def connect_db():
    """Connect to PostgreSQL database"""
    try:
        conn = psycopg2.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD
        )
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return None

def clean_employee_id(value):
    """Clean and convert employee_id to string"""
    if pd.isna(value) or value == '' or value is None:
        return None
    # Convert to string and strip
    return str(value).strip()

def clean_name(value):
    """Clean name field"""
    if pd.isna(value) or value == '' or value is None:
        return None
    # Remove extra spaces and special characters
    value = str(value).strip()
    # Remove multiple spaces
    value = re.sub(r'\s+', ' ', value)
    return value if value else None

def clean_value(value):
    """Clean and convert values"""
    if pd.isna(value) or value == '' or value is None:
        return None
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
    return str(value).strip() if isinstance(value, str) else value

def convert_date(date_str):
    """Convert date from various formats to YYYY-MM-DD"""
    if pd.isna(date_str) or date_str == '' or date_str is None:
        return None
    
    try:
        if isinstance(date_str, datetime):
            return date_str.strftime('%Y-%m-%d')
        
        if isinstance(date_str, str):
            # Remove extra spaces
            date_str = re.sub(r'\s+', ' ', date_str).strip()
            
            # Try DD.MM.YYYY format
            if '.' in date_str:
                parts = date_str.split('.')
                if len(parts) == 3:
                    return f"{parts[2].strip()}-{parts[1].strip()}-{parts[0].strip()}"
            
            # Try DD/MM/YYYY format
            if '/' in date_str:
                parts = date_str.split('/')
                if len(parts) == 3:
                    return f"{parts[2].strip()}-{parts[1].strip()}-{parts[0].strip()}"
            
            # Try DD-MM-YYYY format
            if '-' in date_str:
                parts = date_str.split('-')
                if len(parts) == 3:
                    return f"{parts[2].strip()}-{parts[1].strip()}-{parts[0].strip()}"
            
            # Try YYYY-MM-DD format
            try:
                dt = datetime.strptime(date_str, '%Y-%m-%d')
                return dt.strftime('%Y-%m-%d')
            except:
                pass
        
        return None
    except:
        return None

def has_proceeding_data(row):
    """Check if row has any proceeding data"""
    return (not pd.isna(row.get('proceeding_date')) or 
            not pd.isna(row.get('proceeding_no')) or
            not pd.isna(row.get('amount')))

def preview_excel(excel_file_path):
    """Preview the Excel file structure"""
    try:
        df = pd.read_excel(excel_file_path, header=0)
        print("\n📋 EXCEL PREVIEW")
        print("="*60)
        print(f"Total rows: {len(df)}")
        print(f"Columns: {list(df.columns)}")
        print("\nFirst 5 rows:")
        print(df.head())
        print("="*60)
        
        # Check for missing employee_ids
        missing_ids = df['employee_id'].isna().sum()
        print(f"\n📊 Statistics:")
        print(f"   - Rows with missing employee_id: {missing_ids}")
        print(f"   - Rows with employee_id: {len(df) - missing_ids}")
        
        return True
    except Exception as e:
        print(f"❌ Error previewing file: {e}")
        return False

def import_excel_to_db(excel_file_path):
    """
    Import Excel data to database with proper type handling
    """
    print(f"\n📂 Reading Excel file: {excel_file_path}")
    
    # Read Excel file
    try:
        df = pd.read_excel(excel_file_path, header=0)
        print(f"✅ Excel file loaded. Found {len(df)} rows.")
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return
    
    # Connect to database
    conn = connect_db()
    if not conn:
        return
    
    cur = conn.cursor()
    
    # Track current employee
    current_employee = None
    employees_processed = 0
    proceedings_processed = 0
    skipped_rows = 0
    missing_name_rows = 0
    
    try:
        # Iterate through rows
        for index, row in df.iterrows():
            try:
                # Clean employee_id (convert to string)
                employee_id = clean_employee_id(row.get('employee_id'))
                
                # If this is a new employee row
                if employee_id:
                    # Clean employee data
                    name = clean_name(row.get('name'))
                    designation = clean_value(row.get('designation'))
                    section = clean_value(row.get('section'))
                    mobile = clean_value(row.get('mobile'))
                    email = clean_value(row.get('email'))
                    
                    # Skip if no name (invalid employee)
                    if not name:
                        print(f"⚠️ Row {index + 2}: Employee {employee_id} has no name - skipping")
                        missing_name_rows += 1
                        current_employee = None
                        continue
                    
                    # Check if employee already exists
                    cur.execute("SELECT employee_id FROM employees WHERE employee_id = %s", (employee_id,))
                    exists = cur.fetchone()
                    
                    if not exists:
                        # Insert new employee
                        emp_query = """
                            INSERT INTO employees 
                            (employee_id, name, designation, section, mobile, email) 
                            VALUES (%s, %s, %s, %s, %s, %s)
                        """
                        emp_values = (employee_id, name, designation, section, mobile, email)
                        
                        cur.execute(emp_query, emp_values)
                        employees_processed += 1
                        print(f"✅ Added new employee: {employee_id} - {name}")
                    
                    current_employee = employee_id
                    
                    # Add proceeding if exists in this row
                    if has_proceeding_data(row):
                        proc_query = """
                            INSERT INTO proceedings 
                            (employee_id, proceeding_date, proceeding_no, account_name, 
                             account_number, payment_mode, amount, drawn_date, purpose, 
                             settlement_date, status) 
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """
                        proc_values = (
                            employee_id,
                            convert_date(row.get('proceeding_date')),
                            clean_value(row.get('proceeding_no')),
                            clean_value(row.get('account_name')),
                            clean_value(row.get('account_number')),
                            clean_value(row.get('payment_mode')),
                            clean_value(row.get('amount')),
                            convert_date(row.get('drawn_date')),
                            clean_value(row.get('purpose')),
                            convert_date(row.get('settlement_date')),
                            clean_value(row.get('status')) or 'Open'
                        )
                        
                        cur.execute(proc_query, proc_values)
                        proceedings_processed += 1
                        print(f"  📝 Added proceeding for {employee_id}")
                
                # If no employee_id but has proceeding data and we have current employee
                elif current_employee and has_proceeding_data(row):
                    # Insert as proceeding for current employee
                    proc_query = """
                        INSERT INTO proceedings 
                        (employee_id, proceeding_date, proceeding_no, account_name, 
                         account_number, payment_mode, amount, drawn_date, purpose, 
                         settlement_date, status) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    proc_values = (
                        current_employee,
                        convert_date(row.get('proceeding_date')),
                        clean_value(row.get('proceeding_no')),
                        clean_value(row.get('account_name')),
                        clean_value(row.get('account_number')),
                        clean_value(row.get('payment_mode')),
                        clean_value(row.get('amount')),
                        convert_date(row.get('drawn_date')),
                        clean_value(row.get('purpose')),
                        convert_date(row.get('settlement_date')),
                        clean_value(row.get('status')) or 'Open'
                    )
                    
                    cur.execute(proc_query, proc_values)
                    proceedings_processed += 1
                    print(f"  📝 Added proceeding for {current_employee}")
                
                else:
                    skipped_rows += 1
                
                # Commit every 20 rows
                if (index + 1) % 20 == 0:
                    conn.commit()
                    print(f"💾 Committed at row {index + 1}")
                    
            except Exception as e:
                print(f"❌ Error at row {index + 2}: {e}")
                conn.rollback()
                continue
        
        # Final commit
        conn.commit()
        print("\n" + "="*60)
        print("📊 IMPORT SUMMARY")
        print("="*60)
        print(f"✅ Employees processed: {employees_processed}")
        print(f"✅ Proceedings processed: {proceedings_processed}")
        print(f"⚠️  Rows with missing employee name: {missing_name_rows}")
        print(f"⏭️  Skipped rows (no data): {skipped_rows}")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()
        print("🔌 Database connection closed")

if __name__ == "__main__":
    # Get Excel file path from user
    if len(sys.argv) > 1:
        excel_file = sys.argv[1]
    else:
        excel_file = input("Enter the path to your Excel file: ").strip('"').strip("'")
    
    if os.path.exists(excel_file):
        # Preview first
        print("\n🔍 PREVIEWING EXCEL FILE...")
        if preview_excel(excel_file):
            confirm = input("\n❓ Do you want to proceed with import? (yes/no): ").lower()
            if confirm in ['yes', 'y']:
                # Clear existing data first? (optional)
                clear = input("\n❓ Clear existing data before import? (yes/no): ").lower()
                if clear in ['yes', 'y']:
                    conn = connect_db()
                    if conn:
                        cur = conn.cursor()
                        cur.execute("DELETE FROM proceedings;")
                        cur.execute("DELETE FROM employees;")
                        conn.commit()
                        cur.close()
                        conn.close()
                        print("✅ Existing data cleared.")
                
                import_excel_to_db(excel_file)
            else:
                print("Import cancelled.")
    else:
        print(f"❌ File not found: {excel_file}")