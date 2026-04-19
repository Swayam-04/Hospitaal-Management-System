"""
AI Routes
Handles AI-powered appointment load prediction
"""
from flask import Blueprint, request, jsonify, render_template, redirect
from services.auth_service import AuthService
from services.ai_service import AIService
from datetime import date, datetime

ai_bp = Blueprint('ai', __name__, url_prefix='/ai')

def require_auth():
    """Check if user is authenticated"""
    from flask import redirect
    user = AuthService.get_current_user()
    if not user:
        if request.is_json:
            return jsonify({'error': 'Authentication required'}), 401
        return redirect('/login')
    return user

@ai_bp.route('/predict', methods=['GET', 'POST'])
def predict_load():
    """
    Predict appointment load for a given date
    Accessible to Admin and Doctor roles
    """
    user = require_auth()
    if not user:
        return redirect('/login')
    
    if user.role not in ['admin', 'doctor']:
        if request.is_json:
            return jsonify({'error': 'Insufficient permissions'}), 403
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    try:
        if request.method == 'GET':
            # Get prediction date from query params or use today
            prediction_date = request.args.get('date', date.today().isoformat())
            department = request.args.get('department')
            doctor_id = request.args.get('doctor_id', type=int)
        else:
            data = request.get_json() if request.is_json else request.form
            prediction_date = data.get('date', date.today().isoformat())
            department = data.get('department')
            
            # dict.get() throws if type=int is passed so safely try/catch
            doctor_id = data.get('doctor_id')
            if doctor_id:
                try:
                    doctor_id = int(doctor_id)
                except ValueError:
                    doctor_id = None
        
        # Validation
        if not prediction_date:
            return jsonify({"error": "Date is required"}), 400
        
        success, prediction, message = AIService.predict_appointment_load(
            prediction_date=prediction_date,
            department=department,
            doctor_id=doctor_id
        )
        
        if success:
            if request.is_json:
                return jsonify({
                    'success': True,
                    'prediction': prediction,
                    'message': message,
                    'disclaimer': 'This AI prediction assists in operational planning only. It does not provide medical diagnosis or treatment recommendations.'
                }), 200
            return jsonify({
                'success': True,
                'prediction': prediction,
                'message': message
            }), 200
        else:
            if request.is_json:
                return jsonify({'error': message}), 400
            return jsonify({'error': message}), 400
            
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/analytics', methods=['GET'])
def get_analytics():
    """
    Get AI analytics for dashboard charts (Admin and Doctor)
    """
    user = require_auth()
    if not hasattr(user, 'role'): # Not logged in
        from flask import redirect
        return redirect('/login')
        
    if user.role not in ['admin', 'doctor']:
        if request.is_json:
            return jsonify({'error': 'Insufficient permissions'}), 403
        return jsonify({'error': 'Insufficient permissions'}), 403
        
    doctor_id = None
    department = None
    
    if user.role == 'doctor' and hasattr(user, 'doctor_profile') and user.doctor_profile:
        doctor_id = user.doctor_profile.id
        department = user.doctor_profile.department
        
    # Optional filtering override for admin
    if user.role == 'admin':
        req_dept = request.args.get('department')
        if req_dept:
            department = req_dept
            
    success, data, message = AIService.get_dashboard_analytics(
        doctor_id=doctor_id, 
        department=department
    )
    
    if success:
        return jsonify({'success': True, 'data': data}), 200
    else:
        if request.is_json:
            return jsonify({'error': message}), 500
        return jsonify({'error': message}), 500

@ai_bp.route('/train', methods=['POST'])
def train_model():
    """
    Train the AI model
    Only accessible to Admin
    """
    user = require_auth()
    if not user or user.role != 'admin':
        if request.is_json:
            return jsonify({'error': 'Admin access required'}), 403
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        success, message, accuracy = AIService.train_model()
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'accuracy': accuracy
            }), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/update-history', methods=['POST'])
def update_history():
    """
    Update appointment history for AI training
    Only accessible to Admin
    """
    user = require_auth()
    if not user or user.role != 'admin':
        if request.is_json:
            return jsonify({'error': 'Admin access required'}), 403
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        success, message = AIService.update_appointment_history()
        
        if success:
            return jsonify({
                'success': True,
                'message': message
            }), 200
        else:
            return jsonify({'error': message}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500
