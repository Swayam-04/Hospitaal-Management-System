"""
Authentication Service
Handles user registration, login, and session management
"""
from models import User, Doctor, Patient, db
from flask import session
from werkzeug.security import check_password_hash
from datetime import datetime, date

class AuthService:
    """Service for authentication operations"""
    
    @staticmethod
    def register_user(name, email, password, role, **kwargs):
        """
        Register a new user
        Returns: (success: bool, message: str, user: User or None)
        """
        try:
            # Check if user already exists
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                return False, "Email already registered", None
            
            # Validate role
            if role not in ['admin', 'doctor', 'patient']:
                return False, "Invalid role", None
            
            # Create user
            user = User(
                name=name,
                email=email,
                role=role
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.flush()  # Get user.id
            
            # Create role-specific profile
            if role == 'doctor':
                doctor = Doctor(
                    user_id=user.id,
                    specialization=kwargs.get('specialization', 'General'),
                    department=kwargs.get('department', 'General Medicine'),
                    qualification=kwargs.get('qualification'),
                    experience_years=kwargs.get('experience_years', 0),
                    phone=kwargs.get('phone')
                )
                db.session.add(doctor)
            elif role == 'patient':
                # Ensure date_of_birth is a Python date object or None
                # SQLAlchemy Date columns require date objects, not strings
                date_of_birth = kwargs.get('date_of_birth')
                if date_of_birth is not None and not isinstance(date_of_birth, date):
                    # If somehow a string got through, try to parse it
                    if isinstance(date_of_birth, str):
                        try:
                            date_of_birth = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
                        except ValueError:
                            date_of_birth = None  # Invalid date, set to None
                    else:
                        date_of_birth = None  # Invalid type, set to None
                
                patient = Patient(
                    user_id=user.id,
                    date_of_birth=date_of_birth,  # Python date object or None
                    gender=kwargs.get('gender'),
                    phone=kwargs.get('phone'),
                    address=kwargs.get('address'),
                    emergency_contact=kwargs.get('emergency_contact')
                )
                db.session.add(patient)
            
            db.session.commit()
            return True, "Registration successful", user
            
        except Exception as e:
            db.session.rollback()
            return False, f"Registration failed: {str(e)}", None
    
    @staticmethod
    def login_user(email, password):
        """
        Login user and create session
        Returns: (success: bool, message: str, user: User or None)
        """
        try:
            user = User.query.filter_by(email=email).first()
            
            if not user:
                return False, "Invalid email or password", None
            
            if not user.check_password(password):
                return False, "Invalid email or password", None
            
            # Create session
            session['user_id'] = user.id
            session['user_email'] = user.email
            session['user_role'] = user.role
            session['user_name'] = user.name
            
            return True, "Login successful", user
            
        except Exception as e:
            return False, f"Login failed: {str(e)}", None
    
    @staticmethod
    def logout_user():
        """Logout user and clear session"""
        session.clear()
        return True, "Logout successful"
    
    @staticmethod
    def get_current_user():
        """Get current logged-in user from session"""
        if 'user_id' not in session:
            return None
        
        user_id = session.get('user_id')
        return User.query.get(user_id)
    
    @staticmethod
    def require_role(*allowed_roles):
        """Decorator helper to check user role"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                user = AuthService.get_current_user()
                if not user:
                    return {'error': 'Authentication required'}, 401
                if user.role not in allowed_roles:
                    return {'error': 'Insufficient permissions'}, 403
                return func(*args, **kwargs)
            wrapper.__name__ = func.__name__
            return wrapper
        return decorator
