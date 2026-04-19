"""
Patient Routes
Handles patient-specific operations
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from services.auth_service import AuthService
from services.patient_service import PatientService

patient_bp = Blueprint('patient', __name__, url_prefix='/patient')

def require_patient():
    """Check if user is patient"""
    user = AuthService.get_current_user()
    if not user or user.role != 'patient':
        if request.is_json:
            return jsonify({'error': 'Patient access required'}), 403
        flash('Patient access required', 'error')
        return redirect(url_for('auth.login'))
    return None

@patient_bp.route('/dashboard')
def dashboard():
    """Patient dashboard"""
    check = require_patient()
    if check:
        return check
    
    try:
        user = AuthService.get_current_user()
        patient = PatientService.get_patient_by_user_id(user.id)
        
        if not patient:
            flash('Patient profile not found', 'error')
            return redirect(url_for('auth.logout'))
        
        appointments = PatientService.get_patient_appointments(patient.id)
        
        return render_template('patient/dashboard.html', 
                             patient=patient, 
                             appointments=appointments)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('patient/dashboard.html', patient=None, appointments=[])

@patient_bp.route('/appointments', methods=['GET'])
def appointments():
    """View appointment history"""
    check = require_patient()
    if check:
        return check
    
    try:
        user = AuthService.get_current_user()
        patient = PatientService.get_patient_by_user_id(user.id)
        
        if not patient:
            if request.is_json:
                return jsonify({'error': 'Patient profile not found'}), 404
            flash('Patient profile not found', 'error')
            return redirect(url_for('auth.logout'))
        
        appointments = PatientService.get_patient_appointments(patient.id)
        
        if request.is_json:
            return jsonify({'appointments': [a.to_dict() for a in appointments]}), 200
        return render_template('patient/appointments.html', appointments=appointments)
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error loading appointments: {str(e)}', 'error')
        return render_template('patient/appointments.html', appointments=[])

@patient_bp.route('/appointments/book', methods=['GET', 'POST'])
def book_appointment():
    """Book a new appointment"""
    check = require_patient()
    if check:
        return check
    
    if request.method == 'GET':
        try:
            doctors = PatientService.get_available_doctors()
            return render_template('patient/book_appointment.html', doctors=doctors)
        except Exception as e:
            flash(f'Error loading doctors: {str(e)}', 'error')
            return render_template('patient/book_appointment.html', doctors=[])
    
    try:
        user = AuthService.get_current_user()
        patient = PatientService.get_patient_by_user_id(user.id)
        
        if not patient:
            if request.is_json:
                return jsonify({'error': 'Patient profile not found'}), 404
            flash('Patient profile not found', 'error')
            return redirect(url_for('auth.logout'))
        
        data = request.get_json() if request.is_json else request.form
        
        success, message, appointment = PatientService.book_appointment(
            patient_id=patient.id,
            doctor_id=int(data.get('doctor_id')),
            appointment_date=data.get('appointment_date'),
            appointment_time=data.get('appointment_time'),
            reason=data.get('reason')
        )
        
        if success:
            if request.is_json:
                return jsonify({'message': message, 'appointment': appointment.to_dict()}), 201
            flash('Appointment booked! Please complete payment to confirm.', 'info')
            return redirect(url_for('payment.checkout', appointment_id=appointment.id))
        else:
            if request.is_json:
                return jsonify({'error': message}), 400
            flash(message, 'error')
            return redirect(url_for('patient.book_appointment'))
            
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error booking appointment: {str(e)}', 'error')
        return redirect(url_for('patient.book_appointment'))

@patient_bp.route('/profile', methods=['GET'])
def profile():
    """View patient profile"""
    check = require_patient()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        patient = PatientService.get_patient_by_user_id(user.id)
        if not patient:
            if request.is_json:
                return jsonify({'error': 'Patient profile not found'}), 404
            flash('Patient profile not found', 'error')
            return redirect(url_for('auth.logout'))
        if request.is_json:
            return jsonify({'patient': patient.to_dict()}), 200
        return render_template('patient/profile.html', patient=patient)
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error loading profile: {str(e)}', 'error')
        return redirect(url_for('patient.dashboard'))


# ── Department & Doctor Listing ───────────────────────────────────

@patient_bp.route('/departments', methods=['GET'])
def departments():
    """List all departments with available doctors"""
    check = require_patient()
    if check:
        return check
    try:
        from models import Doctor, db
        dept_results = db.session.query(Doctor.department).filter_by(is_active=True).distinct().all()
        departments_data = {}
        for (dept,) in dept_results:
            if dept:
                doctors = Doctor.query.filter_by(is_active=True, department=dept).all()
                departments_data[dept] = doctors
        selected_dept = request.args.get('dept')
        selected_doctors = departments_data.get(selected_dept, []) if selected_dept else []
        return render_template('patient/departments.html',
                               departments_data=departments_data,
                               selected_dept=selected_dept,
                               selected_doctors=selected_doctors)
    except Exception as e:
        flash(f'Error loading departments: {str(e)}', 'error')
        return render_template('patient/departments.html',
                               departments_data={}, selected_dept=None, selected_doctors=[])
