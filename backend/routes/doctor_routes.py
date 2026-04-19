"""
Doctor Routes
Handles doctor-specific operations
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from services.auth_service import AuthService
from services.doctor_service import DoctorService

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')


def require_doctor():
    """Check if user is doctor"""
    user = AuthService.get_current_user()
    if not user or user.role != 'doctor':
        if request.is_json:
            return jsonify({'error': 'Doctor access required'}), 403
        flash('Doctor access required', 'error')
        return redirect(url_for('auth.login'))
    return None


@doctor_bp.route('/dashboard')
def dashboard():
    """Doctor dashboard"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        stats = DoctorService.get_doctor_stats(doctor.id)
        appointments = DoctorService.get_doctor_appointments(doctor.id)
        return render_template('doctor/dashboard.html',
                               doctor=doctor, stats=stats, appointments=appointments)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('doctor/dashboard.html', doctor=None, stats={}, appointments=[])


@doctor_bp.route('/appointments', methods=['GET'])
def appointments():
    """View assigned appointments"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            if request.is_json:
                return jsonify({'error': 'Doctor profile not found'}), 404
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        appointments = DoctorService.get_doctor_appointments(doctor.id)
        if request.is_json:
            return jsonify({'appointments': [a.to_dict() for a in appointments]}), 200
        return render_template('doctor/appointments.html', appointments=appointments, doctor=doctor)
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error loading appointments: {str(e)}', 'error')
        return render_template('doctor/appointments.html', appointments=[], doctor=None)


@doctor_bp.route('/appointments/<int:appointment_id>/update-status', methods=['POST'])
def update_appointment_status(appointment_id):
    """Update appointment status"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            if request.is_json:
                return jsonify({'error': 'Doctor profile not found'}), 404
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        data = request.get_json() if request.is_json else request.form
        status = data.get('status')
        notes = data.get('notes')
        if status not in ['pending', 'completed', 'cancelled']:
            if request.is_json:
                return jsonify({'error': 'Invalid status'}), 400
            flash('Invalid status', 'error')
            return redirect(url_for('doctor.appointments'))
        success, message, appointment = DoctorService.update_appointment_status(
            appointment_id=appointment_id,
            doctor_id=doctor.id,
            status=status,
            notes=notes
        )
        if success:
            if request.is_json:
                return jsonify({'message': message, 'appointment': appointment.to_dict()}), 200
            flash(message, 'success')
        else:
            if request.is_json:
                return jsonify({'error': message}), 400
            flash(message, 'error')
        return redirect(url_for('doctor.appointments'))
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error updating appointment: {str(e)}', 'error')
        return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/patients/<int:patient_id>', methods=['GET'])
def view_patient(patient_id):
    """View patient details"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            if request.is_json:
                return jsonify({'error': 'Doctor profile not found'}), 404
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        patient = DoctorService.get_patient_details(patient_id)
        if not patient:
            if request.is_json:
                return jsonify({'error': 'Patient not found'}), 404
            flash('Patient not found', 'error')
            return redirect(url_for('doctor.appointments'))
        if request.is_json:
            return jsonify({'patient': patient.to_dict()}), 200
        return render_template('doctor/patient_details.html', patient=patient)
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error loading patient: {str(e)}', 'error')
        return redirect(url_for('doctor.appointments'))


# ── Doctor Status / Leave Management ────────────────────────────────────────

@doctor_bp.route('/leave-management', methods=['GET'])
def leave_management():
    """Leave management page (doctor)"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        leaves = DoctorService.get_my_leaves(doctor.id)
        return render_template('doctor/leave_management.html', doctor=doctor, leaves=leaves)
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return render_template('doctor/leave_management.html', doctor=None, leaves=[])


@doctor_bp.route('/call-off', methods=['POST'])
def set_call_off():
    """Doctor marks themselves as call off"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        note = request.form.get('note', '')
        success, message = DoctorService.set_call_off(doctor.id, note)
        flash(message, 'success' if success else 'error')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('doctor.leave_management'))


@doctor_bp.route('/mark-available', methods=['POST'])
def mark_available():
    """Doctor marks themselves as available"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        success, message = DoctorService.mark_available(doctor.id)
        flash(message, 'success' if success else 'error')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('doctor.leave_management'))


@doctor_bp.route('/request-leave', methods=['POST'])
def request_leave():
    """Doctor submits leave request"""
    check = require_doctor()
    if check:
        return check
    try:
        user = AuthService.get_current_user()
        doctor = DoctorService.get_doctor_by_user_id(user.id)
        if not doctor:
            flash('Doctor profile not found', 'error')
            return redirect(url_for('auth.logout'))
        leave_date = request.form.get('leave_date')
        leave_type = request.form.get('leave_type', 'casual')
        reason = request.form.get('reason', '')
        if not leave_date:
            flash('Please select a leave date', 'error')
            return redirect(url_for('doctor.leave_management'))
        success, message, _ = DoctorService.request_leave(doctor.id, leave_date, leave_type, reason)
        flash(message, 'success' if success else 'error')
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('doctor.leave_management'))
