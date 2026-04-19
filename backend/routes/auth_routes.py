"""
Authentication Routes
Handles user registration, login, and logout
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session, flash
from services.auth_service import AuthService
from datetime import datetime, date

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'GET':
        return render_template('auth/register.html')
    
    try:
        data = request.get_json() if request.is_json else request.form
        
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'patient')
        
        # Validation
        if not name or not email or not password:
            if request.is_json:
                return jsonify({'error': 'Name, email, and password are required'}), 400
            flash('Name, email, and password are required', 'error')
            return render_template('auth/register.html')
        
        # Parse date_of_birth from string to Python date object
        # SQLAlchemy Date columns require Python date objects, not strings
        date_of_birth = None
        date_of_birth_str = data.get('date_of_birth')
        if date_of_birth_str:
            try:
                # Parse YYYY-MM-DD format from HTML date input
                date_of_birth = datetime.strptime(date_of_birth_str, '%Y-%m-%d').date()
            except (ValueError, TypeError) as e:
                # Handle invalid date format gracefully
                if request.is_json:
                    return jsonify({'error': f'Invalid date format. Use YYYY-MM-DD format.'}), 400
                flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
                return render_template('auth/register.html')
        
        # Register user
        success, message, user = AuthService.register_user(
            name=name,
            email=email,
            password=password,
            role=role,
            specialization=data.get('specialization'),
            department=data.get('department'),
            qualification=data.get('qualification'),
            experience_years=data.get('experience_years', 0),
            phone=data.get('phone'),
            date_of_birth=date_of_birth,  # Now a Python date object or None
            gender=data.get('gender'),
            address=data.get('address'),
            emergency_contact=data.get('emergency_contact')
        )
        
        if success:
            if request.is_json:
                return jsonify({'message': message, 'user': user.to_dict()}), 201
            flash(message, 'success')
            return redirect(url_for('auth.login'))
        else:
            if request.is_json:
                return jsonify({'error': message}), 400
            flash(message, 'error')
            return render_template('auth/register.html')
            
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Registration error: {str(e)}', 'error')
        return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'GET':
        return render_template('auth/login.html')
    
    try:
        data = request.get_json() if request.is_json else request.form
        
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            if request.is_json:
                return jsonify({'error': 'Email and password are required'}), 400
            flash('Email and password are required', 'error')
            return render_template('auth/login.html')
        
        success, message, user = AuthService.login_user(email, password)
        
        if success:
            if request.is_json:
                return jsonify({'message': message, 'user': user.to_dict()}), 200
            
            # Redirect based on role
            role = user.role
            if role == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif role == 'doctor':
                return redirect(url_for('doctor.dashboard'))
            else:
                return redirect(url_for('patient.dashboard'))
        else:
            if request.is_json:
                return jsonify({'error': message}), 401
            flash(message, 'error')
            return render_template('auth/login.html')
            
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Login error: {str(e)}', 'error')
        return render_template('auth/login.html')

@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():
    """User logout"""
    AuthService.logout_user()
    
    if request.is_json:
        return jsonify({'message': 'Logout successful'}), 200
    
    flash('Logged out successfully', 'info')
    return redirect(url_for('auth.login'))
