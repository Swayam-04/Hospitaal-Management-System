"""
Script to create default admin user
Run this once to create the default admin account
"""
from app import app, db
from models import User
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

def create_admin():
    """Create default admin user"""
    with app.app_context():
        # Check if admin already exists
        admin = User.query.filter_by(email='admin@hospital.com').first()
        if admin:
            print("Admin user already exists!")
            return
        
        # Create admin user
        admin = User(
            name='System Admin',
            email='admin@hospital.com',
            role='admin'
        )
        admin.set_password('admin123')
        
        db.session.add(admin)
        db.session.commit()
        
        print("Default admin user created successfully!")
        print("Email: admin@hospital.com")
        print("Password: admin123")
        print("IMPORTANT: Change this password in production!")

if __name__ == '__main__':
    create_admin()
