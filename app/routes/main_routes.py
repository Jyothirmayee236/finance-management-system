from flask import Blueprint, render_template, redirect, url_for, session
from app.services import database_sqlite as database_service
from app.routes.auth_routes import login_required

bp = Blueprint('main', __name__, url_prefix='/')

@bp.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login_page'))

@bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard home page with statistics"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        # Get all employees
        cur.execute("SELECT * FROM employees ORDER BY employee_id")
        employees = cur.fetchall()
        
        # Get ALL proceedings (not just recent)
        cur.execute("""
            SELECT p.*, e.name as employee_name, e.employee_id 
            FROM proceedings p
            JOIN employees e ON p.employee_id = e.employee_id
            ORDER BY p.proceeding_date DESC
        """)
        all_proceedings = cur.fetchall()
        
        # Get status counts
        cur.execute("SELECT COUNT(*) FROM proceedings")
        total_proceedings = cur.fetchone()[0] or 0
        
        cur.execute("SELECT COUNT(*) FROM proceedings WHERE status = 'Open'")
        open_count = cur.fetchone()[0] or 0
        
        cur.execute("SELECT COUNT(*) FROM proceedings WHERE status = 'Closed'")
        closed_count = cur.fetchone()[0] or 0
        
        cur.execute("SELECT COUNT(*) FROM proceedings WHERE status = 'Verification'")
        verification_count = cur.fetchone()[0] or 0
        
        cur.close()
        conn.close()
        
        stats = {
            'total_employees': len(employees) if employees else 0,
            'total_proceedings': total_proceedings,
            'open_count': open_count,
            'closed_count': closed_count,
            'verification_count': verification_count
        }
        
        # Convert all proceedings
        proceedings_list = []
        for proc in all_proceedings:
            proceedings_list.append({
                'proceeding_date': proc['proceeding_date'].strftime('%d-%m-%Y') if proc['proceeding_date'] else None,
                'employee_id': proc['employee_id'],
                'employee_name': proc['employee_name'],
                'proceeding_no': proc['proceeding_no'],
                'amount': proc['amount'],
                'status': proc['status']
            })
        
        return render_template('pages/dashboard.html', 
                             stats=stats, 
                             all_proceedings=proceedings_list,
                             user_role=session.get('role', 'editor'))
        
    except Exception as e:
        current_app.logger.error(f"Dashboard error: {e}")
        stats = {
            'total_employees': 0,
            'total_proceedings': 0,
            'open_count': 0,
            'closed_count': 0,
            'verification_count': 0
        }
        return render_template('pages/dashboard.html', 
                             stats=stats, 
                             all_proceedings=[],
                             user_role=session.get('role', 'editor'))
    
@bp.route('/health')
def health():
    """Health check endpoint"""
    return {'status': 'healthy', 'message': 'Server is running'}