from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.services import database_sqlite as database_service
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime

bp = Blueprint('auth', __name__, url_prefix='/auth')

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('auth.login_page'))
        return f(*args, **kwargs)
    return decorated_function

# Admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('auth.login_page'))
        if session.get('role') != 'admin':
            flash('You do not have permission to access this page', 'danger')
            return redirect(url_for('main.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Editor required decorator (admin or editor)
def editor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('auth.login_page'))
        if session.get('role') not in ['admin', 'editor']:
            flash('You do not have permission to access this page', 'danger')
            return redirect(url_for('main.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/login-page')
def login_page():
    """Show login page"""
    if 'user_id' in session:
        return redirect(url_for('main.dashboard'))
    return render_template('login.html')

@bp.route('/login', methods=['POST'])
def login():
    """Process login form"""
    username = request.form.get('username')
    password = request.form.get('password')
    
    if not username or not password:
        flash('Please enter username and password', 'danger')
        return redirect(url_for('auth.login_page'))
    
    try:
        conn = database_service.get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user:
            # Convert to dict
            columns = ['id', 'username', 'password', 'role', 'name', 'email', 'created_at']
            user_dict = dict(zip(columns, user))
            
            if check_password_hash(user_dict['password'], password):
                session['user_id'] = user_dict['id']
                session['username'] = user_dict['username']
                session['role'] = user_dict['role']
                session['name'] = user_dict['name']
                
                flash(f'Welcome back, {user_dict["name"] or username}!', 'success')
                
                return redirect(url_for('main.dashboard'))
        
        flash('Invalid username or password', 'danger')
        return redirect(url_for('auth.login_page'))
            
    except Exception as e:
        flash(f'Login error: {str(e)}', 'danger')
        return redirect(url_for('auth.login_page'))

@bp.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('auth.login_page'))

@bp.route('/create-editor', methods=['GET', 'POST'])
@admin_required
def create_editor():
    """Create new editor account (admin only)"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        email = request.form.get('email')
        
        if not username or not password:
            flash('Username and password are required', 'danger')
            return redirect(url_for('auth.create_editor'))
        
        hashed_password = generate_password_hash(password)
        
        try:
            conn = database_service.get_db_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO users (username, password, role, name, email, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (username, hashed_password, 'editor', name, email, datetime.now()))
            
            conn.commit()
            cur.close()
            conn.close()
            
            flash(f'Editor account created successfully for {username}', 'success')
            return redirect(url_for('main.dashboard'))
            
        except Exception as e:
            if 'UNIQUE constraint failed' in str(e):
                flash('Username already exists', 'danger')
            else:
                flash(f'Error creating account: {str(e)}', 'danger')
            return redirect(url_for('auth.create_editor'))
    
    return render_template('create_editor.html')

@bp.route('/profile')
@login_required
def profile():
    """View user profile"""
    return render_template('profile.html', 
                         user={
                             'username': session.get('username'),
                             'name': session.get('name'),
                             'role': session.get('role')
                         })