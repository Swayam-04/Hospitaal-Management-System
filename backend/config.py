"""
Configuration file for Hospital Management System
"""
import os
from datetime import timedelta

class Config:
    """Base configuration class"""
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    # Use SQLite for easier setup (change to PostgreSQL for production)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///hospital.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT settings
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_ALGORITHM = 'HS256'
    
    # AI Model settings
    AI_MODEL_PATH = os.environ.get('AI_MODEL_PATH') or 'ai_models/appointment_load_model.pkl'
    AI_TRAINING_DATA_PATH = os.environ.get('AI_TRAINING_DATA_PATH') or 'ai_models/training_data.csv'
    
    # Application settings
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    PORT = int(os.environ.get('PORT', 5000))
    
    # NDHM Compliance Note
    # This system follows NDHM (National Digital Health Mission) guidelines
    # for data privacy and security in Indian healthcare systems
    # All patient data access is role-based and logged
