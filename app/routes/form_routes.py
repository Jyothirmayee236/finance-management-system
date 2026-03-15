from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.services import database_sqlite as database_service
from app.routes.auth_routes import login_required

bp = Blueprint('form', __name__, url_prefix='/form')

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_proceeding():
    if request.method == 'POST':
        try:
            # Get all form data
            form_data = {
                'employee_id': request.form.get('employee_id'),
                'name': request.form.get('name'),
                'designation': request.form.get('designation'),
                'section': request.form.get('section'),
                'mobile': request.form.get('mobile'),
                'email': request.form.get('email'),
                'proceeding_date': request.form.get('proceeding_date'),
                'proceeding_no': request.form.get('proceeding_no'),
                'account_name': request.form.get('account_name'),
                'account_number': request.form.get('account_number'),
                'payment_mode': request.form.get('payment_mode'),
                'amount': request.form.get('amount'),
                'drawn_date': request.form.get('drawn_date'),
                'purpose': request.form.get('purpose'),
                'settlement_date': request.form.get('settlement_date'),
                'status': request.form.get('status', 'Open')
            }
            
            # Check if employee exists
            existing_employee = database_service.check_employee_exists(form_data['employee_id'])
            
            if existing_employee:
                # Employee exists - only add proceeding
                database_service.insert_proceeding(form_data)
                flash(f'✅ New proceeding added for existing employee: {form_data["employee_id"]}', 'success')
            else:
                # New employee - add both employee and proceeding
                database_service.insert_employee(form_data)
                database_service.insert_proceeding(form_data)
                flash(f'✅ New employee and proceeding added successfully!', 'success')
            
            return redirect(url_for('form.add_proceeding'))
            
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'danger')
            return redirect(url_for('form.add_proceeding'))
    
    # GET request - show the form
    return render_template('pages/add_proceeding.html')