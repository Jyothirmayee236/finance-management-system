"""
Export routes for Finance Proceeding Management System
"""
from flask import Blueprint, request, Response, jsonify
from app.services import database_sqlite as database_service
from app.services import csv_service
from app.routes.auth_routes import login_required, editor_required

bp = Blueprint('export', __name__, url_prefix='/export')

@bp.route('/csv')
@login_required
@editor_required
def export_csv():
    """Export all data to CSV in the exact format matching your sample"""
    try:
        # Get search parameters from request
        search_query = request.args.get('search', '').strip()
        search_year = request.args.get('year', '').strip()
        
        # Get filtered data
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
        
        if search_query:
            query += " AND (e.employee_id LIKE ? OR e.name LIKE ?)"
            params.append(f'%{search_query}%')
            params.append(f'%{search_query}%')
        
        if search_year:
            query += " AND strftime('%Y', p.proceeding_date) < ?"
            params.append(search_year)
        
        query += " ORDER BY e.employee_id, p.proceeding_date DESC"
        
        cur.execute(query, params)
        raw_data = cur.fetchall()
        cur.close()
        conn.close()
        
        # Get column names
        columns = ['employee_id', 'name', 'designation', 'section', 'mobile', 'email',
                  'id', 'proceeding_date', 'proceeding_no', 'account_name', 
                  'account_number', 'payment_mode', 'amount', 'drawn_date', 
                  'purpose', 'settlement_date', 'status']
        
        # Group by employee
        employees = {}
        for row in raw_data:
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
            
            if row_dict['id']:
                employees[emp_id]['proceedings'].append({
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
        
        # Generate CSV in exact sample format
        csv_data, filename = csv_service.generate_filtered_csv(
            employees_list, 
            search_id=search_query, 
            search_year=search_year
        )
        
        # Create response with CSV data
        response = Response(
            csv_data,
            mimetype='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Type': 'text/csv; charset=utf-8'
            }
        )
        
        return response
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/data')
@login_required
@editor_required
def get_export_data():
    """Get data as JSON for preview"""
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
        
        columns = ['employee_id', 'name', 'designation', 'section', 'mobile', 'email',
                  'proceeding_date', 'proceeding_no', 'account_name', 'account_number',
                  'payment_mode', 'amount', 'drawn_date', 'purpose', 'settlement_date', 'status']
        
        result = [dict(zip(columns, row)) for row in data]
        
        return jsonify({
            'success': True,
            'count': len(result),
            'data': result
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500