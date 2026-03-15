"""
Edit routes for Finance Proceeding Management System
"""
from flask import Blueprint, request, jsonify, render_template
from app.services import database_sqlite as database_service
from app.routes.auth_routes import login_required, editor_required

bp = Blueprint('edit', __name__, url_prefix='/edit')

# ========== PROCEEDING EDIT FUNCTIONS ==========

@bp.route('/proceeding/<int:proceeding_id>', methods=['GET'])
@login_required
def get_proceeding(proceeding_id):
    """Get proceeding details for editing"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM proceedings WHERE id = ?", (proceeding_id,))
        proceeding = cur.fetchone()
        cur.close()
        conn.close()
        
        if proceeding:
            # Convert to dict
            columns = ['id', 'employee_id', 'proceeding_date', 'proceeding_no', 
                      'account_name', 'account_number', 'payment_mode', 'amount',
                      'drawn_date', 'purpose', 'settlement_date', 'status']
            return jsonify(dict(zip(columns, proceeding)))
        return jsonify({'error': 'Proceeding not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/proceeding/<int:proceeding_id>', methods=['POST'])
@login_required
@editor_required
def update_proceeding(proceeding_id):
    """Update proceeding details"""
    try:
        data = request.get_json()
        
        query = """
            UPDATE proceedings 
            SET proceeding_date = ?,
                proceeding_no = ?,
                account_name = ?,
                account_number = ?,
                payment_mode = ?,
                amount = ?,
                drawn_date = ?,
                purpose = ?,
                settlement_date = ?,
                status = ?
            WHERE id = ?
        """
        params = (
            data.get('proceeding_date'),
            data.get('proceeding_no'),
            data.get('account_name'),
            data.get('account_number'),
            data.get('payment_mode'),
            data.get('amount'),
            data.get('drawn_date'),
            data.get('purpose'),
            data.get('settlement_date'),
            data.get('status'),
            proceeding_id
        )
        
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        
        # Get updated proceeding
        cur.execute("SELECT * FROM proceedings WHERE id = ?", (proceeding_id,))
        updated = cur.fetchone()
        cur.close()
        conn.close()
        
        columns = ['id', 'employee_id', 'proceeding_date', 'proceeding_no', 
                  'account_name', 'account_number', 'payment_mode', 'amount',
                  'drawn_date', 'purpose', 'settlement_date', 'status']
        
        return jsonify({
            'success': True, 
            'message': 'Proceeding updated successfully',
            'proceeding': dict(zip(columns, updated))
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/status/<int:proceeding_id>', methods=['POST'])
@login_required
@editor_required
def update_status(proceeding_id):
    """Quick update status only"""
    try:
        data = request.get_json()
        new_status = data.get('status')
        
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        cur.execute("UPDATE proceedings SET status = ? WHERE id = ?", (new_status, proceeding_id))
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({
            'success': True, 
            'message': f'Status updated to {new_status}',
            'status': new_status
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ========== EMPLOYEE EDIT FUNCTIONS ==========

@bp.route('/employee/<employee_id>', methods=['GET'])
@login_required
def get_employee(employee_id):
    """Get employee details for editing"""
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
        employee = cur.fetchone()
        cur.close()
        conn.close()
        
        if employee:
            columns = ['employee_id', 'name', 'designation', 'section', 'mobile', 'email']
            return jsonify(dict(zip(columns, employee)))
        return jsonify({'error': 'Employee not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/employee/<employee_id>', methods=['POST'])
@login_required
@editor_required
def update_employee(employee_id):
    """Update employee details"""
    try:
        data = request.get_json()
        
        query = """
            UPDATE employees 
            SET name = ?,
                designation = ?,
                section = ?,
                mobile = ?,
                email = ?
            WHERE employee_id = ?
        """
        params = (
            data.get('name'),
            data.get('designation'),
            data.get('section'),
            data.get('mobile'),
            data.get('email'),
            employee_id
        )
        
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        
        # Get updated employee
        cur.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
        updated = cur.fetchone()
        cur.close()
        conn.close()
        
        columns = ['employee_id', 'name', 'designation', 'section', 'mobile', 'email']
        
        return jsonify({
            'success': True, 
            'message': 'Employee updated successfully',
            'employee': dict(zip(columns, updated))
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500