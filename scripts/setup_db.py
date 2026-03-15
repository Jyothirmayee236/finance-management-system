"""
Script to create database tables
"""
import psycopg2
import os
import sys

# Add the parent directory to path so we can import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import Config

# SQL to create tables with employee_id as PRIMARY KEY
sql = """
-- Create employees table with employee_id as PRIMARY KEY
CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    designation VARCHAR(255),
    section VARCHAR(255),
    mobile VARCHAR(20),
    email VARCHAR(255)
);

-- Create proceedings table with foreign key reference
CREATE TABLE IF NOT EXISTS proceedings (
    id SERIAL PRIMARY KEY,
    employee_id VARCHAR(50) REFERENCES employees(employee_id) ON DELETE CASCADE,
    proceeding_date DATE,
    proceeding_no VARCHAR(100),
    account_name VARCHAR(255),
    account_number VARCHAR(100),
    payment_mode VARCHAR(50),
    amount DECIMAL(10,2),
    drawn_date DATE,
    purpose TEXT,
    settlement_date DATE,
    status VARCHAR(50) CHECK (status IN ('Open', 'Closed', 'Verification'))
);

-- Create indexes for faster searches
CREATE INDEX IF NOT EXISTS idx_proceedings_date ON proceedings(proceeding_date);
CREATE INDEX IF NOT EXISTS idx_proceedings_status ON proceedings(status);
"""

# Connect and execute
try:
    print("🔄 Connecting to database...")
    conn = psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD
    )
    cur = conn.cursor()
    print("✅ Connected! Creating tables...")
    cur.execute(sql)
    conn.commit()
    print("✅ Tables created successfully!")
    print("   - Employees table created (employee_id as PRIMARY KEY)")
    print("   - Proceedings table created")
    print("   - Indexes created")
except Exception as e:
    print(f"❌ Error: {e}")
finally:
    if 'conn' in locals() and conn:
        cur.close()
        conn.close()
        print("🔌 Database connection closed")