"""
Main Flask Application Entry Point
Hospital Management System with AI-powered Appointment Load Prediction
"""
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

from config import Config

# Initialize Flask app
app = Flask(__name__, template_folder='../templates', static_folder='../static')
app.config.from_object(Config)

# Import db from models and initialize with app
from models import db
db.init_app(app)

# Initialize other extensions
from flask_migrate import Migrate
migrate = Migrate(app, db)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# Import models (must be after db initialization)
from models import User, Doctor, Patient, Appointment, AppointmentHistory, DoctorLeave, Payment

# Import routes
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp
from routes.doctor_routes import doctor_bp
from routes.patient_routes import patient_bp
from routes.ai_routes import ai_bp
from routes.payment_routes import payment_bp

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(doctor_bp)
app.register_blueprint(patient_bp)
app.register_blueprint(ai_bp)
app.register_blueprint(payment_bp)

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200

@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    db.session.rollback()
    return render_template('errors/500.html'), 500

def create_tables():
    """Create database tables"""
    with app.app_context():
        try:
            db.create_all()
            print("Database tables created successfully!")
            print(f"Razorpay Key Loaded: {os.environ.get('RAZORPAY_KEY_ID', 'None')}")
            
            # ── Safe Startup Schema Validation (Adds missing Payment columns) ──
            from sqlalchemy import text
            def add_column(table, col, col_def):
                try:
                    db.session.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {col_def}"))
                    db.session.commit()
                    print(f"Added column {col} to {table}")
                except Exception as e:
                    db.session.rollback()

            add_column('appointments', 'payment_id', 'VARCHAR(100)')
            add_column('appointments', 'payment_status', "VARCHAR(20) DEFAULT 'Pending'")
            add_column('appointments', 'payment_amount', 'FLOAT DEFAULT 0.0')
            add_column('appointments', 'payment_method', 'VARCHAR(50)')
            add_column('appointments', 'payment_time', 'DATETIME')
            add_column('appointments', 'razorpay_order_id', 'VARCHAR(100)')
            add_column('appointments', 'razorpay_payment_id', 'VARCHAR(100)')
            
        except Exception as e:
            # Tables might already exist, which is fine
            print(f"Database check: {str(e)}")
        
        # Create default admin user if it doesn't exist
        try:
            from models import User
            admin = User.query.filter_by(email='admin@hospital.com').first()
            if not admin:
                admin = User(
                    name='System Admin',
                    email='admin@hospital.com',
                    role='admin'
                )
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                print("Default admin user created: admin@hospital.com / admin123")
                print("IMPORTANT: Change the default password in production!")
            else:
                print("Admin user already exists.")
        except Exception as e:
            print(f"Admin user check: {str(e)}")

if __name__ == '__main__':
    # Create tables on startup
    create_tables()
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=app.config['PORT'])
