"""
Delete routes for Finance Proceeding Management System
"""
from flask import Blueprint, request, jsonify
from app.services import database_sqlite as database_service
from app.routes.auth_routes import login_required, admin_required

bp = Blueprint('delete', __name__, url_prefix='/delete')

@bp.route('/proceeding/<int:proceeding_id>', methods=['POST'])
@login_required
@admin_required
def delete_proceeding(proceeding_id):
    """Delete a single proceeding"""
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

@bp.route('/employee/<employee_id>', methods=['POST'])
@login_required
@admin_required
def delete_employee(employee_id):
    """Delete an employee and all their proceedings"""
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