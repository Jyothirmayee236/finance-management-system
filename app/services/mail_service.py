"""
Mail service for sending emails with proceedings table
"""
from flask import render_template
from flask_mail import Mail, Message
from app.config import Config
from datetime import datetime

mail = Mail()

def init_mail(app):
    """Initialize mail with app"""
    app.config['MAIL_SERVER'] = Config.MAIL_SERVER
    app.config['MAIL_PORT'] = Config.MAIL_PORT
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = Config.MAIL_USERNAME
    app.config['MAIL_PASSWORD'] = Config.MAIL_PASSWORD
    app.config['MAIL_DEFAULT_SENDER'] = Config.MAIL_SENDER #"financeoffice@rguktn.ac.in"
    mail.init_app(app)

def send_proceeding_email(employee_data, proceedings, custom_message, recipient_email):
    """Send email with proceedings table"""
    try:
        # Create email subject
        subject = f"📋 Finance Proceedings Report: {employee_data.get('name')} ({employee_data.get('employee_id')})"
        
        # Render HTML table for proceedings
        proceedings_html = render_template('components/proceedings_table.html', 
                                         proceedings=proceedings,
                                         employee=employee_data,
                                         custom_message=custom_message,
                                         now=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Create message
        msg = Message(
            subject=subject,
            recipients=[recipient_email],
            html=proceedings_html,
            sender="financeoffice@rguktn.ac.in"
            
        )
        #sender=Config.MAIL_SENDER
        # Send email
        mail.send(msg)
        return True, "Email sent successfully!"
        
    except Exception as e:
        return False, str(e)

def send_bulk_email(employee_data, proceedings, custom_message, recipient_email, cc_emails=None, subject=None):
    """Send bulk email with CC support"""
    try:
        from datetime import datetime
        
        # Create email subject
        if not subject:
            subject = f"📋 Finance Proceedings Report: {employee_data.get('name')}"
        
        # Render HTML table for proceedings
        proceedings_html = render_template('components/proceedings_table.html', 
                                         proceedings=proceedings,
                                         employee=employee_data,
                                         custom_message=custom_message,
                                         now=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Create message
        msg = Message(
            subject=subject,
            recipients=[recipient_email],
            cc=cc_emails or [],
            html=proceedings_html,
            sender=Config.MAIL_SENDER
        )
        
        # Send email
        mail.send(msg)
        return True, "Email sent successfully!"
        
    except Exception as e:
        return False, str(e)