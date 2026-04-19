"""
AI Service for Appointment Load Prediction
Uses machine learning to predict appointment load based on historical data
Note: This AI feature assists in operational decision-making, NOT medical diagnosis
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib
import os
from datetime import datetime, date, timedelta
from models import Appointment, AppointmentHistory, Doctor, db

class AIService:
    """Service for AI-powered appointment load prediction"""
    
    MODEL_PATH = 'ai_models/appointment_load_model.pkl'
    ENCODER_PATH = 'ai_models/label_encoders.pkl'
    
    @staticmethod
    def prepare_training_data():
        """
        Prepare training data from appointment history
        Returns: DataFrame with features and labels
        """
        try:
            # Get historical appointments
            appointments = Appointment.query.filter(
                Appointment.status.in_(['completed', 'pending'])
            ).all()
            
            if len(appointments) < 10:
                # If not enough data, generate synthetic data for demo
                return AIService._generate_synthetic_data()
            
            data = []
            for apt in appointments:
                doctor = Doctor.query.get(apt.doctor_id)
                if not doctor:
                    continue
                
                # Calculate load category based on appointments per day
                day_appointments = Appointment.query.filter_by(
                    appointment_date=apt.appointment_date,
                    doctor_id=apt.doctor_id
                ).count()
                
                # Categorize load
                if day_appointments <= 5:
                    load = 'low'
                elif day_appointments <= 10:
                    load = 'medium'
                else:
                    load = 'high'
                
                # Extract features
                appt_date = apt.appointment_date
                day_of_week = appt_date.weekday()  # 0=Monday, 6=Sunday
                month = appt_date.month
                day = appt_date.day
                
                data.append({
                    'day_of_week': day_of_week,
                    'month': month,
                    'day': day,
                    'department': doctor.department,
                    'doctor_id': apt.doctor_id,
                    'load_category': load
                })
            
            df = pd.DataFrame(data)
            return df
            
        except Exception as e:
            print(f"Error preparing training data: {str(e)}")
            return AIService._generate_synthetic_data()
    
    @staticmethod
    def _generate_synthetic_data():
        """Generate synthetic training data for demo purposes"""
        np.random.seed(42)
        data = []
        
        departments = ['Cardiology', 'Orthopedics', 'General Medicine', 'Pediatrics', 'Dermatology']
        
        for i in range(200):
            date_obj = date.today() - timedelta(days=np.random.randint(1, 365))
            day_of_week = date_obj.weekday()
            month = date_obj.month
            day = date_obj.day
            department = np.random.choice(departments)
            doctor_id = np.random.randint(1, 10)
            
            # Simulate load based on day of week (weekends are lower)
            base_load = 5 if day_of_week < 5 else 2
            appointments = base_load + np.random.randint(-2, 8)
            
            if appointments <= 5:
                load = 'low'
            elif appointments <= 10:
                load = 'medium'
            else:
                load = 'high'
            
            data.append({
                'day_of_week': day_of_week,
                'month': month,
                'day': day,
                'department': department,
                'doctor_id': doctor_id,
                'load_category': load
            })
        
        return pd.DataFrame(data)
    
    @staticmethod
    def train_model():
        """
        Train the appointment load prediction model
        Returns: (success: bool, message: str, accuracy: float or None)
        """
        try:
            # Prepare data
            df = AIService.prepare_training_data()
            
            if df.empty:
                return False, "No training data available", None
            
            # Encode categorical features
            le_department = LabelEncoder()
            le_load = LabelEncoder()
            
            df['department_encoded'] = le_department.fit_transform(df['department'])
            df['load_category_encoded'] = le_load.fit_transform(df['load_category'])
            
            # Features
            X = df[['day_of_week', 'month', 'day', 'department_encoded', 'doctor_id']]
            y = df['load_category_encoded']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Train model
            model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
            model.fit(X_train, y_train)
            
            # Calculate accuracy
            accuracy = model.score(X_test, y_test)
            
            # Create directory if it doesn't exist
            os.makedirs('ai_models', exist_ok=True)
            
            # Save model and encoders
            joblib.dump(model, AIService.MODEL_PATH)
            joblib.dump({
                'department': le_department,
                'load': le_load
            }, AIService.ENCODER_PATH)
            
            return True, f"Model trained successfully with {accuracy:.2%} accuracy", accuracy
            
        except Exception as e:
            return False, f"Error training model: {str(e)}", None
    
    @staticmethod
    def predict_appointment_load(prediction_date, department=None, doctor_id=None):
        """
        Predict appointment load for a given date
        Args:
            prediction_date: date object or string (YYYY-MM-DD)
            department: optional department name
            doctor_id: optional doctor ID
        
        Returns: (success: bool, prediction: dict or None, message: str)
        """
        try:
            # Check if model exists
            if not os.path.exists(AIService.MODEL_PATH):
                # Train model if it doesn't exist
                success, msg, _ = AIService.train_model()
                if not success:
                    return False, None, f"Model not available: {msg}"
            
            # Load model and encoders
            model = joblib.load(AIService.MODEL_PATH)
            encoders = joblib.load(AIService.ENCODER_PATH)
            
            # Parse date
            if isinstance(prediction_date, str):
                prediction_date = datetime.strptime(prediction_date, '%Y-%m-%d').date()
            elif isinstance(prediction_date, datetime):
                prediction_date = prediction_date.date()
            
            # Extract features
            day_of_week = prediction_date.weekday()
            month = prediction_date.month
            day = prediction_date.day
            
            # Handle department encoding
            if department:
                try:
                    department_encoded = encoders['department'].transform([department])[0]
                except ValueError:
                    # If department not in training data, use most common
                    department_encoded = 0
            else:
                department_encoded = 0
            
            # Handle doctor_id
            if not doctor_id:
                doctor_id = 1  # Default
            
            # Prepare feature vector
            features = np.array([[day_of_week, month, day, department_encoded, doctor_id]])
            
            # Predict
            prediction_encoded = model.predict(features)[0]
            prediction_proba = model.predict_proba(features)[0]
            
            # Decode prediction
            load_category = encoders['load'].inverse_transform([prediction_encoded])[0]
            
            # Get probabilities for each category
            categories = encoders['load'].classes_
            probabilities = {
                cat: float(prob) for cat, prob in zip(categories, prediction_proba)
            }
            
            return True, {
                'date': prediction_date.isoformat(),
                'predicted_load': load_category,
                'probabilities': probabilities,
                'confidence': float(max(prediction_proba))
            }, "Prediction successful"
            
        except Exception as e:
            return False, None, f"Error making prediction: {str(e)}"
    
    @staticmethod
    def get_dashboard_analytics(doctor_id=None, department=None):
        """Get analytics data for the dashboard"""
        from sqlalchemy import func
        from models import db, Appointment, Doctor
        
        try:
            today = date.today()
            analytics = {
                'historical': {'labels': [], 'data': []},
                'departments': {'labels': [], 'data': []},
                'forecast': {'labels': [], 'data': []}
            }
            
            # 1. Historical Data (Last 7 Days)
            start_date = today - timedelta(days=6)
            query = db.session.query(
                Appointment.appointment_date, 
                func.count(Appointment.id)
            ).filter(
                Appointment.appointment_date >= start_date,
                Appointment.appointment_date <= today
            )
            if doctor_id: query = query.filter(Appointment.doctor_id == doctor_id)
            hist_stats = dict(query.group_by(Appointment.appointment_date).all())
            
            for i in range(6, -1, -1):
                d = today - timedelta(days=i)
                analytics['historical']['labels'].append(d.strftime('%b %d'))
                # SQLite returns dates as strings, PostgreSQL as date objects
                count = hist_stats.get(d, hist_stats.get(str(d), 0))
                analytics['historical']['data'].append(count)
                
            # 2. Department Distribution (Last 30 Days)
            thirty_days_ago = today - timedelta(days=30)
            dept_query = db.session.query(
                Doctor.department,
                func.count(Appointment.id)
            ).join(Appointment).filter(
                Appointment.appointment_date >= thirty_days_ago
            )
            if doctor_id: dept_query = dept_query.filter(Doctor.id == doctor_id)
            elif department: dept_query = dept_query.filter(Doctor.department == department)
            
            dept_stats = dept_query.group_by(Doctor.department).all()
            for dept, count in dept_stats:
                if dept:
                    analytics['departments']['labels'].append(dept)
                    analytics['departments']['data'].append(count)
                
            # 3. Weekly Forecast (Next 7 Days)
            for i in range(1, 8):
                d = today + timedelta(days=i)
                analytics['forecast']['labels'].append(d.strftime('%a'))
                
                success, prediction, _ = AIService.predict_appointment_load(
                    prediction_date=d,
                    department=department,
                    doctor_id=doctor_id
                )
                
                predicted_val = 0
                if success:
                    probs = prediction.get('probabilities', {})
                    # Calculate estimated expected appointments
                    # low: ~3, medium: ~8, high: ~15
                    expected_count = (probs.get('low', 0) * 3) + (probs.get('medium', 0) * 8) + (probs.get('high', 0) * 15)
                    predicted_val = round(expected_count)
                
                analytics['forecast']['data'].append(predicted_val)
                
            return True, analytics, "Analytics fetched successfully"
        except Exception as e:
            return False, None, f"Error gathering analytics: {str(e)}"
    
    @staticmethod
    def update_appointment_history():
        """
        Update appointment history table from completed appointments
        This should be run periodically to maintain historical data
        """
        try:
            # Get completed appointments from last 30 days
            cutoff_date = date.today() - timedelta(days=30)
            
            appointments = Appointment.query.filter(
                Appointment.status == 'completed',
                Appointment.appointment_date >= cutoff_date
            ).all()
            
            # Group by date, department, doctor
            history_data = {}
            for apt in appointments:
                doctor = Doctor.query.get(apt.doctor_id)
                if not doctor:
                    continue
                
                key = (apt.appointment_date, doctor.department, apt.doctor_id)
                if key not in history_data:
                    history_data[key] = 0
                history_data[key] += 1
            
            # Insert or update history
            for (appt_date, dept, doc_id), count in history_data.items():
                # Check if record exists
                existing = AppointmentHistory.query.filter_by(
                    date=appt_date,
                    department=dept,
                    doctor_id=doc_id
                ).first()
                
                if existing:
                    existing.total_appointments = count
                    # Categorize load
                    if count <= 5:
                        existing.load_category = 'low'
                    elif count <= 10:
                        existing.load_category = 'medium'
                    else:
                        existing.load_category = 'high'
                else:
                    # Categorize load
                    if count <= 5:
                        load_cat = 'low'
                    elif count <= 10:
                        load_cat = 'medium'
                    else:
                        load_cat = 'high'
                    
                    history = AppointmentHistory(
                        date=appt_date,
                        department=dept,
                        doctor_id=doc_id,
                        total_appointments=count,
                        load_category=load_cat
                    )
                    db.session.add(history)
            
            db.session.commit()
            return True, "Appointment history updated successfully"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error updating history: {str(e)}"
