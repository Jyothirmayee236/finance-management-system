from flask import Blueprint, request, jsonify, render_template
from app.services import database_sqlite as database_service
from app.services import mail_service
from app.routes.auth_routes import login_required, admin_required
from datetime import datetime
from flask_mail import Message
from app.config import Config
from app.services.mail_service import mail

bp = Blueprint('mail', __name__, url_prefix='/mail')

@bp.route('/send', methods=['POST'])
@login_required
@admin_required
def send_mail():
    try:
        data = request.get_json()
        employee_id = data.get('employee_id')
        message = data.get('message', '')
        recipient = data.get('recipient')
        
        # Get employee details
        employee = database_service.get_employee_by_id(employee_id)
        if not employee:
            return jsonify({'success': False, 'error': 'Employee not found'})
        
        # Get proceedings for this employee
        proceedings = database_service.get_proceedings_by_employee(employee_id)
        
        # Send email
        success, result = mail_service.send_proceeding_email(
            employee_data=employee,
            proceedings=proceedings if proceedings else [],
            custom_message=message,
            recipient_email=recipient
        )
        
        if success:
            return jsonify({'success': True, 'message': 'Email sent successfully!'})
        else:
            return jsonify({'success': False, 'error': result})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@bp.route('/send-bulk-report', methods=['POST'])
@login_required
@admin_required
def send_bulk_report():
    """Send filtered records to multiple recipients"""
    try:
        data = request.get_json()
        recipients = data.get('recipients', [])
        cc = data.get('cc', [])
        subject = data.get('subject', 'Proceedings Report')
        message = data.get('message', '')
        records = data.get('records', [])
        send_to = data.get('sendTo', 'both')
        
        if not recipients:
            return jsonify({'success': False, 'error': 'No recipients specified'}), 400
        
        # Generate report summary
        total_employees = len(records)
        total_proceedings = sum(len(r.get('proceedings', [])) for r in records)
        
        # Create email content using the template
        report_html = render_template('components/bulk_report.html',
                                    records=records,
                                    total_employees=total_employees,
                                    total_proceedings=total_proceedings,
                                    message=message,
                                    send_to=send_to,
                                    now=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Send to all recipients
        success_count = 0
        fail_count = 0
        failed_emails = []
        
        for recipient in recipients:
            try:
                msg = Message(
                    subject=subject,
                    recipients=[recipient],
                    cc=cc,
                    html=report_html,
                    sender=Config.MAIL_DEFAULT_SENDER
                )
                mail.send(msg)
                success_count += 1
                print(f"✅ Sent to {recipient}")
            except Exception as e:
                fail_count += 1
                failed_emails.append(recipient)
                print(f"❌ Failed to send to {recipient}: {e}")
        
        return jsonify({
            'success': True,
            'message': f'Sent to {success_count} recipients',
            'sent_count': success_count,
            'fail_count': fail_count,
            'failed_emails': failed_emails
        })
        
    except Exception as e:
        print(f"Error in send_bulk_report: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/preview/<employee_id>')
@login_required
def preview_mail(employee_id):
    """Preview email content for debugging"""
    employee = database_service.get_employee_by_id(employee_id)
    proceedings = database_service.get_proceedings_by_employee(employee_id)
    
    return render_template('components/proceedings_table.html',
                         proceedings=proceedings if proceedings else [],
                         employee=employee if employee else {},
                         now=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@bp.route('/test', methods=['GET'])
def test_route():
    return jsonify({'message': 'Mail routes are working!'})