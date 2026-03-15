"""
View Routes for Finance Proceeding Management System
Handles displaying records with role-based access control
"""

from flask import Blueprint, render_template, request, session, jsonify, current_app
from app.services import database_sqlite as database_service
from app.routes.auth_routes import login_required, admin_required, editor_required
from datetime import datetime

bp = Blueprint('view', __name__, url_prefix='/view')

@bp.route('/records')
@login_required
def view_records():
    """Display all records with search and filter"""
    try:
        # Get search parameters from URL
        search_query = request.args.get('search', '').strip()
        search_status = request.args.get('status', '').strip()
        year_less_than = request.args.get('year_less_than', '').strip()
        specific_years_param = request.args.get('specific_years', '').strip()
        
        # Parse specific years
        specific_years = []
        if specific_years_param:
            specific_years = [y.strip() for y in specific_years_param.split(',') if y.strip()]
        
        # Get user role from session
        user_role = session.get('role', 'editor')
        
        # Get database connection
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        # Base query
        query = """
            SELECT 
                e.employee_id, e.name, e.designation, e.section, e.mobile, e.email,
                p.id, p.proceeding_date, p.proceeding_no, p.account_name, 
                p.account_number, p.payment_mode, p.amount, p.drawn_date, 
                p.purpose, p.settlement_date, p.status
            FROM employees e
            LEFT JOIN proceedings p ON e.employee_id = p.employee_id
            WHERE 1=1
        """
        params = []
        
        # Add search conditions (search by ID or Name)
        # SQLite uses LIKE (case-insensitive by default, but we'll handle in Python)
        if search_query:
            query += " AND (e.employee_id LIKE ? OR e.name LIKE ?)"
            params.append(f'%{search_query}%')
            params.append(f'%{search_query}%')
        
        # Add year less than filter (on drawn_date) - SQLite version using strftime
        if year_less_than:
            query += " AND strftime('%Y', p.drawn_date) < ?"
            params.append(year_less_than)
        
        # Add specific years filter (on drawn_date) - SQLite version
        if specific_years:
            placeholders = ','.join(['?'] * len(specific_years))
            query += f" AND strftime('%Y', p.drawn_date) IN ({placeholders})"
            params.extend(specific_years)
        
        # Add status filter
        if search_status:
            query += " AND p.status = ?"
            params.append(search_status)
        
        query += " ORDER BY e.employee_id, p.proceeding_date DESC"
        
        cur.execute(query, params)
        raw_data = cur.fetchall()
        cur.close()
        conn.close()
        
        # Group by employee (using Python instead of SQL's json_agg)
        employees = {}
        for row in raw_data:
            # Convert row to dict if it's not already
            if hasattr(row, 'keys'):
                row_dict = dict(row)
            else:
                # If row is a tuple, map to column names manually
                columns = ['employee_id', 'name', 'designation', 'section', 'mobile', 'email',
                          'id', 'proceeding_date', 'proceeding_no', 'account_name', 
                          'account_number', 'payment_mode', 'amount', 'drawn_date', 
                          'purpose', 'settlement_date', 'status']
                row_dict = dict(zip(columns, row))
            
            emp_id = row_dict['employee_id']
            if emp_id not in employees:
                employees[emp_id] = {
                    'employee_id': emp_id,
                    'name': row_dict['name'],
                    'designation': row_dict['designation'],
                    'section': row_dict['section'],
                    'mobile': row_dict['mobile'],
                    'email': row_dict['email'],
                    'proceedings': []
                }
            
            if row_dict.get('id'):
                employees[emp_id]['proceedings'].append({
                    'id': row_dict['id'],
                    'proceeding_date': row_dict['proceeding_date'],
                    'proceeding_no': row_dict['proceeding_no'],
                    'account_name': row_dict['account_name'],
                    'account_number': row_dict['account_number'],
                    'payment_mode': row_dict['payment_mode'],
                    'amount': row_dict['amount'],
                    'drawn_date': row_dict['drawn_date'],
                    'purpose': row_dict['purpose'],
                    'settlement_date': row_dict['settlement_date'],
                    'status': row_dict['status']
                })
        
        employees_list = list(employees.values())
        
        # Calculate statistics
        total_employees = len(employees_list)
        total_proceedings = 0
        open_count = 0
        closed_count = 0
        verification_count = 0
        
        for emp in employees_list:
            if emp.get('proceedings'):
                total_proceedings += len(emp['proceedings'])
                for p in emp['proceedings']:
                    status = p.get('status', '')
                    if status == 'Open':
                        open_count += 1
                    elif status == 'Closed':
                        closed_count += 1
                    elif status == 'Verification':
                        verification_count += 1
        
        stats = {
            'total_employees': total_employees,
            'total_proceedings': total_proceedings,
            'open_count': open_count,
            'closed_count': closed_count,
            'verification_count': verification_count
        }
        
        return render_template('pages/view_records.html', 
                             employees=employees_list, 
                             stats=stats,
                             search_query=search_query,
                             search_status=search_status,
                             year_less_than=year_less_than,
                             selected_years=','.join(specific_years),
                             user_role=user_role)
        
    except Exception as e:
        current_app.logger.error(f"Error in view_records: {e}")
        return render_template('pages/view_records.html', 
                             employees=[], 
                             stats={'total_employees': 0, 'total_proceedings': 0, 
                                   'open_count': 0, 'closed_count': 0, 'verification_count': 0},
                             search_query='', search_status='', 
                             year_less_than='', selected_years='',
                             user_role=session.get('role', 'editor'))

@bp.route('/proceeding/<int:proceeding_id>')
@login_required
def get_proceeding(proceeding_id):
    """Get single proceeding details (for view modal)"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT p.*, e.name as employee_name, e.employee_id 
            FROM proceedings p
            JOIN employees e ON p.employee_id = e.employee_id
            WHERE p.id = ?
        """, (proceeding_id,))
        
        proceeding = cur.fetchone()
        cur.close()
        conn.close()
        
        if proceeding:
            # Convert to dict
            if hasattr(proceeding, 'keys'):
                return jsonify(dict(proceeding))
            else:
                # If tuple, map to column names
                columns = ['id', 'employee_id', 'proceeding_date', 'proceeding_no', 
                          'account_name', 'account_number', 'payment_mode', 'amount',
                          'drawn_date', 'purpose', 'settlement_date', 'status',
                          'employee_name', 'employee_id2']
                return jsonify(dict(zip(columns, proceeding)))
        return jsonify({'error': 'Proceeding not found'}), 404
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/employee/<employee_id>')
@login_required
def get_employee(employee_id):
    """Get single employee details"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
        employee = cur.fetchone()
        cur.close()
        conn.close()
        
        if employee:
            if hasattr(employee, 'keys'):
                return jsonify(dict(employee))
            else:
                # If tuple, map to column names
                columns = ['employee_id', 'name', 'designation', 'section', 'mobile', 'email']
                return jsonify(dict(zip(columns, employee)))
        return jsonify({'error': 'Employee not found'}), 404
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/stats')
@login_required
def get_stats():
    """Get real-time statistics (for dashboard updates)"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT COUNT(*) FROM employees")
        total_employees = cur.fetchone()[0] or 0
        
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
        
        return jsonify({
            'total_employees': total_employees,
            'total_proceedings': total_proceedings,
            'open_count': open_count,
            'closed_count': closed_count,
            'verification_count': verification_count
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Admin-only routes
@bp.route('/admin/delete-proceeding/<int:proceeding_id>', methods=['POST'])
@admin_required
def admin_delete_proceeding(proceeding_id):
    """Delete a proceeding (admin only)"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT id FROM proceedings WHERE id = ?", (proceeding_id,))
        if not cur.fetchone():
            return jsonify({'success': False, 'error': 'Proceeding not found'}), 404
        
        cur.execute("DELETE FROM proceedings WHERE id = ?", (proceeding_id,))
        conn.commit()
        
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Proceeding deleted successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/admin/delete-employee/<employee_id>', methods=['POST'])
@admin_required
def admin_delete_employee(employee_id):
    """Delete an employee and all their proceedings (admin only)"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT employee_id FROM employees WHERE employee_id = ?", (employee_id,))
        if not cur.fetchone():
            return jsonify({'success': False, 'error': 'Employee not found'}), 404
        
        cur.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
        conn.commit()
        
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Employee deleted successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Editor routes (accessible by both admin and editor)
@bp.route('/export')
@editor_required
def export_data():
    """Export data (both roles can export)"""
    try:
        search_query = request.args.get('search', '').strip()
        search_year = request.args.get('year', '').strip()
        
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        query = """
            SELECT 
                e.employee_id, e.name, e.designation, e.section, e.mobile, e.email,
                p.proceeding_date, p.proceeding_no, p.account_name, p.account_number,
                p.payment_mode, p.amount, p.drawn_date, p.purpose, p.settlement_date, p.status
            FROM employees e
            LEFT JOIN proceedings p ON e.employee_id = p.employee_id
            WHERE 1=1
        """
        params = []
        
        if search_query:
            query += " AND (e.employee_id LIKE ? OR e.name LIKE ?)"
            params.append(f'%{search_query}%')
            params.append(f'%{search_query}%')
        
        if search_year:
            query += " AND strftime('%Y', p.proceeding_date) < ?"
            params.append(search_year)
        
        query += " ORDER BY e.employee_id, p.proceeding_date"
        
        cur.execute(query, params)
        data = cur.fetchall()
        cur.close()
        conn.close()
        
        result = []
        for row in data:
            if hasattr(row, 'keys'):
                result.append(dict(row))
            else:
                # If tuple, map to column names
                columns = ['employee_id', 'name', 'designation', 'section', 'mobile', 'email',
                          'proceeding_date', 'proceeding_no', 'account_name', 'account_number',
                          'payment_mode', 'amount', 'drawn_date', 'purpose', 'settlement_date', 'status']
                result.append(dict(zip(columns, row)))
        
        return jsonify({
            'success': True,
            'count': len(result),
            'data': result
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Error handlers
@bp.errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403

@bp.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404

@bp.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500