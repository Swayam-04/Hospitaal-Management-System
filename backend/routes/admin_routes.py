"""
Admin Routes
Handles admin-specific operations
"""
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash, session
from services.auth_service import AuthService
from services.admin_service import AdminService
from models import Doctor, DoctorLeave, db
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def require_admin():
    """Check if user is admin"""
    user = AuthService.get_current_user()
    if not user or user.role != 'admin':
        if request.is_json:
            return jsonify({'error': 'Admin access required'}), 403
        flash('Admin access required', 'error')
        return redirect(url_for('auth.login'))
    return None

@admin_bp.route('/dashboard')
def dashboard():
    """Admin dashboard"""
    check = require_admin()
    if check:
        return check
    
    try:
        stats = AdminService.get_dashboard_stats()
        return render_template('admin/dashboard.html', stats=stats)
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('admin/dashboard.html', stats={})

@admin_bp.route('/doctors', methods=['GET'])
def list_doctors():
    """List all doctors"""
    check = require_admin()
    if check:
        return check
    
    try:
        doctors = AdminService.get_all_doctors()
        if request.is_json:
            return jsonify({'doctors': [d.to_dict() for d in doctors]}), 200
        return render_template('admin/doctors.html', doctors=doctors)
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error loading doctors: {str(e)}', 'error')
        return render_template('admin/doctors.html', doctors=[])

@admin_bp.route('/doctors/add', methods=['GET', 'POST'])
def add_doctor():
    """Add a new doctor"""
    check = require_admin()
    if check:
        return check
    
    if request.method == 'GET':
        return render_template('admin/add_doctor.html')
    
    try:
        data = request.get_json() if request.is_json else request.form
        
        success, message, doctor = AdminService.add_doctor(
            name=data.get('name'),
            email=data.get('email'),
            password=data.get('password', 'default123'),  # Default password, should be changed
            specialization=data.get('specialization'),
            department=data.get('department'),
            qualification=data.get('qualification'),
            experience_years=int(data.get('experience_years', 0)),
            phone=data.get('phone')
        )
        
        if success:
            if request.is_json:
                return jsonify({'message': message, 'doctor': doctor.to_dict()}), 201
            flash(message, 'success')
            return redirect(url_for('admin.list_doctors'))
        else:
            if request.is_json:
                return jsonify({'error': message}), 400
            flash(message, 'error')
            return render_template('admin/add_doctor.html')
            
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error adding doctor: {str(e)}', 'error')
        return render_template('admin/add_doctor.html')

@admin_bp.route('/doctors/<int:doctor_id>/update', methods=['GET', 'POST'])
def update_doctor(doctor_id):
    """Update doctor information"""
    check = require_admin()
    if check:
        return check
    
    if request.method == 'GET':
        doctor = AdminService.get_doctor_by_id(doctor_id)
        if not doctor:
            flash('Doctor not found', 'error')
            return redirect(url_for('admin.list_doctors'))
        return render_template('admin/update_doctor.html', doctor=doctor)
    
    try:
        data = request.get_json() if request.is_json else request.form
        
        success, message, doctor = AdminService.update_doctor(
            doctor_id=doctor_id,
            specialization=data.get('specialization'),
            department=data.get('department'),
            qualification=data.get('qualification'),
            experience_years=int(data.get('experience_years', 0)) if data.get('experience_years') else None,
            phone=data.get('phone'),
            is_active=data.get('is_active') == 'true' if isinstance(data.get('is_active'), str) else data.get('is_active')
        )
        
        if success:
            if request.is_json:
                return jsonify({'message': message, 'doctor': doctor.to_dict()}), 200
            flash(message, 'success')
            return redirect(url_for('admin.list_doctors'))
        else:
            if request.is_json:
                return jsonify({'error': message}), 400
            flash(message, 'error')
            return redirect(url_for('admin.update_doctor', doctor_id=doctor_id))
            
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error updating doctor: {str(e)}', 'error')
        return redirect(url_for('admin.list_doctors'))

@admin_bp.route('/doctors/<int:doctor_id>/delete', methods=['POST'])
def delete_doctor(doctor_id):
    """Delete a doctor"""
    check = require_admin()
    if check:
        return check
    
    try:
        success, message = AdminService.delete_doctor(doctor_id)
        
        if success:
            if request.is_json:
                return jsonify({'message': message}), 200
            flash(message, 'success')
        else:
            if request.is_json:
                return jsonify({'error': message}), 400
            flash(message, 'error')
            
        return redirect(url_for('admin.list_doctors'))
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error deleting doctor: {str(e)}', 'error')
        return redirect(url_for('admin.list_doctors'))

@admin_bp.route('/patients', methods=['GET'])
def list_patients():
    """List all patients"""
    check = require_admin()
    if check:
        return check
    
    try:
        patients = AdminService.get_all_patients()
        if request.is_json:
            return jsonify({'patients': [p.to_dict() for p in patients]}), 200
        return render_template('admin/patients.html', patients=patients)
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error loading patients: {str(e)}', 'error')
        return render_template('admin/patients.html', patients=[])

@admin_bp.route('/appointments', methods=['GET'])
def list_appointments():
    """List all appointments"""
    check = require_admin()
    if check:
        return check

    try:
        appointments = AdminService.get_all_appointments()
        if request.is_json:
            return jsonify({'appointments': [a.to_dict() for a in appointments]}), 200
        return render_template('admin/appointments.html', appointments=appointments)
    except Exception as e:
        if request.is_json:
            return jsonify({'error': str(e)}), 500
        flash(f'Error loading appointments: {str(e)}', 'error')
        return render_template('admin/appointments.html', appointments=[])


@admin_bp.route('/appointments/<int:appointment_id>/update-status', methods=['POST'])
def update_appointment_status(appointment_id):
    """Admin updates any appointment status"""
    check = require_admin()
    if check:
        return check
    try:
        data = request.get_json(silent=True) or request.form
        status = data.get('status')
        notes = data.get('notes', '')
        if not status:
            return jsonify({'success': False, 'message': 'Status is required'}), 400
        success, message, appointment = AdminService.update_appointment_status(
            appointment_id=appointment_id,
            status=status,
            notes=notes
        )
        if success:
            return jsonify({'success': True, 'message': message,
                            'appointment': appointment.to_dict()}), 200
        return jsonify({'success': False, 'message': message}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ── Doctor Status Management ────────────────────────────────────────────────

@admin_bp.route('/doctor-status')
def doctor_status_overview():
    """Overview of all doctors and their statuses"""
    check = require_admin()
    if check:
        return check
    try:
        doctors = Doctor.query.filter_by(is_active=True).all()
        pending_leaves = DoctorLeave.query.filter_by(approved='pending')\
            .order_by(DoctorLeave.created_at.desc()).all()
        return render_template('admin/doctor_status.html',
                               doctors=doctors, pending_leaves=pending_leaves)
    except Exception as e:
        flash(f'Error loading status: {str(e)}', 'error')
        return render_template('admin/doctor_status.html', doctors=[], pending_leaves=[])


@admin_bp.route('/doctors/<int:doctor_id>/set-status', methods=['POST'])
def set_doctor_status(doctor_id):
    """Admin sets doctor status"""
    check = require_admin()
    if check:
        return check
    try:
        data = request.form
        new_status = data.get('status')
        note = data.get('note', '')
        if new_status not in ('available', 'call_off', 'leave'):
            flash('Invalid status', 'error')
            return redirect(url_for('admin.doctor_status_overview'))
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            flash('Doctor not found', 'error')
            return redirect(url_for('admin.doctor_status_overview'))
        doctor.status = new_status
        doctor.status_note = note
        doctor.updated_at = datetime.utcnow()
        db.session.commit()
        flash(f'Dr. {doctor.user.name} status updated to {new_status.replace("_", " ").title()}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('admin.doctor_status_overview'))


@admin_bp.route('/leaves')
def list_leaves():
    """List all leave requests"""
    check = require_admin()
    if check:
        return check
    try:
        leaves = DoctorLeave.query.order_by(DoctorLeave.created_at.desc()).all()
        return render_template('admin/doctor_status.html',
                               doctors=Doctor.query.filter_by(is_active=True).all(),
                               pending_leaves=leaves)
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('admin.doctor_status_overview'))


@admin_bp.route('/leaves/<int:leave_id>/approve', methods=['POST'])
def approve_leave(leave_id):
    """Approve a leave request"""
    check = require_admin()
    if check:
        return check
    try:
        leave = DoctorLeave.query.get(leave_id)
        if not leave:
            flash('Leave not found', 'error')
            return redirect(url_for('admin.doctor_status_overview'))
        leave.approved = 'approved'
        leave.reviewed_at = datetime.utcnow()
        # Set doctor status to leave
        leave.doctor.status = 'leave'
        leave.doctor.status_note = f'Leave approved for {leave.leave_date}'
        db.session.commit()
        # SMS notification
        try:
            from services.sms_service import SMSService
            if leave.doctor.phone:
                SMSService.send_leave_approval(
                    phone=leave.doctor.phone,
                    doctor_name=leave.doctor.user.name,
                    leave_date=str(leave.leave_date),
                    approved=True
                )
        except Exception:
            pass
        flash(f'Leave approved for Dr. {leave.doctor.user.name}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('admin.doctor_status_overview'))


@admin_bp.route('/leaves/<int:leave_id>/reject', methods=['POST'])
def reject_leave(leave_id):
    """Reject a leave request"""
    check = require_admin()
    if check:
        return check
    try:
        leave = DoctorLeave.query.get(leave_id)
        if not leave:
            flash('Leave not found', 'error')
            return redirect(url_for('admin.doctor_status_overview'))
        leave.approved = 'rejected'
        leave.reviewed_at = datetime.utcnow()
        db.session.commit()
        try:
            from services.sms_service import SMSService
            if leave.doctor.phone:
                SMSService.send_leave_approval(
                    phone=leave.doctor.phone,
                    doctor_name=leave.doctor.user.name,
                    leave_date=str(leave.leave_date),
                    approved=False
                )
        except Exception:
            pass
        flash(f'Leave rejected for Dr. {leave.doctor.user.name}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'error')
    return redirect(url_for('admin.doctor_status_overview'))


# ── Departments ─────────────────────────────────────────────────────────────

@admin_bp.route('/departments')
def departments():
    """View doctors grouped by department"""
    check = require_admin()
    if check:
        return check
    try:
        from sqlalchemy import func
        dept_results = db.session.query(Doctor.department).filter_by(is_active=True).distinct().all()
        departments_data = {}
        for (dept,) in dept_results:
            if dept:
                doctors = Doctor.query.filter_by(is_active=True, department=dept).all()
                departments_data[dept] = doctors
        return render_template('admin/departments.html', departments_data=departments_data)
    except Exception as e:
        flash(f'Error loading departments: {str(e)}', 'error')
        return render_template('admin/departments.html', departments_data={})
