import sqlite3
import csv
import os

# Path to your SQLite database
db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'finance.db')
conn = sqlite3.connect(db_path)
cur = conn.cursor()

print("=" * 50)
print("📥 IMPORTING DATA TO SQLITE")
print("=" * 50)

# First, clear existing data (optional - comment out if you want to keep existing data)
print("Clearing existing data...")
cur.execute("DELETE FROM proceedings")
cur.execute("DELETE FROM employees")
conn.commit()

# Import employees
print("\n📋 Importing employees...")
emp_count = 0
with open('C:/Users/jyoge/OneDrive/Desktop/edata.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)  # Skip header row
    print(f"Headers: {headers}")
    
    for row in reader:
        try:
            # Assuming columns: employee_id, name, designation, section, mobile, email
            cur.execute('''
                INSERT INTO employees 
                (employee_id, name, designation, section, mobile, email)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (row[0], row[1], row[2], row[3], row[4], row[5]))
            emp_count += 1
            if emp_count % 10 == 0:
                print(f"  ✅ {emp_count} employees imported...")
        except Exception as e:
            print(f"  ❌ Error importing employee {row[0] if len(row) > 0 else 'unknown'}: {e}")

print(f"\n✅ Total employees imported: {emp_count}")

# Import proceedings
print("\n📋 Importing proceedings...")
proc_count = 0
with open('C:/Users/jyoge/OneDrive/Desktop/pdata.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)  # Skip header row
    print(f"Headers: {headers}")
    
    for row in reader:
        try:
            # Based on your proceedings table structure, adjust the columns as needed
            # Typical columns: id, employee_id, proceeding_date, proceeding_no, account_name, 
            # account_number, payment_mode, amount, drawn_date, purpose, settlement_date, status
            cur.execute('''
                INSERT INTO proceedings 
                (id, employee_id, proceeding_date, proceeding_no, account_name, 
                 account_number, payment_mode, amount, drawn_date, purpose, 
                 settlement_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (row[0], row[1], row[2], row[3], row[4], row[5], row[6], 
                  row[7], row[8], row[9], row[10], row[11]))
            proc_count += 1
            if proc_count % 10 == 0:
                print(f"  ✅ {proc_count} proceedings imported...")
        except Exception as e:
            print(f"  ❌ Error importing proceeding {row[0] if len(row) > 0 else 'unknown'}: {e}")

print(f"\n✅ Total proceedings imported: {proc_count}")

# Commit changes
conn.commit()

# Verify the import
print("\n" + "=" * 50)
print("📊 IMPORT SUMMARY")
print("=" * 50)

cur.execute("SELECT COUNT(*) FROM employees")
emp_total = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM proceedings")
proc_total = cur.fetchone()[0]

print(f"Employees in database: {emp_total}")
print(f"Proceedings in database: {proc_total}")

if emp_total > 0:
    print("\n📋 Sample employees:")
    cur.execute("SELECT employee_id, name FROM employees LIMIT 5")
    for row in cur.fetchall():
        print(f"  - {row[0]}: {row[1]}")

conn.close()
print("\n✅ Import complete!")