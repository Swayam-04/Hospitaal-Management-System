"""
Doctor Service
Handles doctor-specific business logic
"""
from models import Doctor, Patient, Appointment, DoctorLeave, db
from datetime import datetime, date


class DoctorService:
    """Service for doctor operations"""
    
    @staticmethod
    def get_doctor_by_user_id(user_id):
        """Get doctor by user ID"""
        try:
            return Doctor.query.filter_by(user_id=user_id).first()
        except Exception as e:
            raise Exception(f"Error fetching doctor: {str(e)}")
    
    @staticmethod
    def get_doctor_stats(doctor_id):
        """Get doctor statistics"""
        try:
            total_appointments = Appointment.query.filter_by(doctor_id=doctor_id).count()
            pending_appointments = Appointment.query.filter_by(doctor_id=doctor_id, status='pending').count()
            completed_appointments = Appointment.query.filter_by(doctor_id=doctor_id, status='completed').count()
            today_appointments = Appointment.query.filter_by(
                doctor_id=doctor_id, 
                appointment_date=date.today()
            ).count()
            
            return {
                'total_appointments': total_appointments,
                'pending_appointments': pending_appointments,
                'completed_appointments': completed_appointments,
                'today_appointments': today_appointments
            }
        except Exception as e:
            raise Exception(f"Error fetching doctor stats: {str(e)}")
    
    @staticmethod
    def get_doctor_appointments(doctor_id, status=None):
        """Get appointments for a doctor"""
        try:
            query = Appointment.query.filter_by(doctor_id=doctor_id)
            if status:
                query = query.filter_by(status=status)
            return query.order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).all()
        except Exception as e:
            raise Exception(f"Error fetching appointments: {str(e)}")
    
    @staticmethod
    def update_appointment_status(appointment_id, doctor_id, status, notes=None):
        """
        Update appointment status
        Returns: (success: bool, message: str, appointment: Appointment or None)
        """
        try:
            appointment = Appointment.query.get(appointment_id)
            
            if not appointment:
                return False, "Appointment not found", None
            
            if appointment.doctor_id != doctor_id:
                return False, "Unauthorized: This appointment does not belong to you", None
            
            appointment.status = status
            if notes:
                appointment.notes = notes
            appointment.updated_at = datetime.utcnow()
            
            db.session.commit()

            # Send SMS if cancellation or completion
            if status in ('cancelled', 'completed') and appointment.patient and appointment.patient.phone:
                try:
                    from services.sms_service import SMSService
                    if status == 'cancelled':
                        SMSService.send_appointment_cancellation(
                            phone=appointment.patient.phone,
                            patient_name=appointment.patient.user.name,
                            doctor_name=appointment.doctor.user.name,
                            date=str(appointment.appointment_date)
                        )
                    elif status == 'completed':
                        SMSService.send_appointment_completion(
                            phone=appointment.patient.phone,
                            patient_name=appointment.patient.user.name,
                            doctor_name=appointment.doctor.user.name
                        )
                except Exception:
                    pass  # SMS failure should not block status update
            
            return True, "Appointment status updated successfully", appointment
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error updating appointment: {str(e)}", None
    
    @staticmethod
    def get_patient_details(patient_id):
        """Get patient details"""
        try:
            return Patient.query.get(patient_id)
        except Exception as e:
            raise Exception(f"Error fetching patient: {str(e)}")

    # ── Doctor Status Management ────────────────────────────────────────────────

    @staticmethod
    def set_call_off(doctor_id, note=None):
        """Mark doctor as call off (unavailable today)"""
        try:
            doctor = Doctor.query.get(doctor_id)
            if not doctor:
                return False, "Doctor not found"
            doctor.status = 'call_off'
            doctor.status_note = note
            doctor.updated_at = datetime.utcnow()
            db.session.commit()
            return True, "Status set to Call Off"
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}"

    @staticmethod
    def mark_available(doctor_id):
        """Mark doctor as available"""
        try:
            doctor = Doctor.query.get(doctor_id)
            if not doctor:
                return False, "Doctor not found"
            doctor.status = 'available'
            doctor.status_note = None
            doctor.updated_at = datetime.utcnow()
            db.session.commit()
            return True, "Status set to Available"
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}"

    @staticmethod
    def request_leave(doctor_id, leave_date_str, leave_type, reason):
        """Submit a leave request"""
        try:
            doctor = Doctor.query.get(doctor_id)
            if not doctor:
                return False, "Doctor not found", None
            leave_date = datetime.strptime(leave_date_str, '%Y-%m-%d').date()
            leave = DoctorLeave(
                doctor_id=doctor_id,
                leave_date=leave_date,
                leave_type=leave_type or 'casual',
                reason=reason,
                approved='pending'
            )
            db.session.add(leave)
            db.session.commit()
            return True, "Leave request submitted successfully", leave
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}", None

    @staticmethod
    def get_my_leaves(doctor_id):
        """Get all leaves for a doctor"""
        try:
            return DoctorLeave.query.filter_by(doctor_id=doctor_id)\
                .order_by(DoctorLeave.created_at.desc()).all()
        except Exception as e:
            raise Exception(f"Error: {str(e)}")
