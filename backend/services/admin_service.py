"""
Admin Service
Handles admin-specific business logic
"""
from models import User, Doctor, Patient, Appointment, db
from services.auth_service import AuthService
from datetime import datetime, date

class AdminService:
    """Service for admin operations"""
    
    @staticmethod
    def get_dashboard_stats():
        """Get dashboard statistics"""
        try:
            total_doctors = Doctor.query.filter_by(is_active=True).count()
            total_patients = Patient.query.count()
            total_appointments = Appointment.query.count()
            pending_appointments = Appointment.query.filter_by(status='pending').count()
            today_appointments = Appointment.query.filter_by(appointment_date=date.today()).count()
            
            return {
                'total_doctors': total_doctors,
                'total_patients': total_patients,
                'total_appointments': total_appointments,
                'pending_appointments': pending_appointments,
                'today_appointments': today_appointments
            }
        except Exception as e:
            raise Exception(f"Error fetching dashboard stats: {str(e)}")
    
    @staticmethod
    def get_all_doctors():
        """Get all doctors"""
        try:
            return Doctor.query.filter_by(is_active=True).all()
        except Exception as e:
            raise Exception(f"Error fetching doctors: {str(e)}")
    
    @staticmethod
    def get_doctor_by_id(doctor_id):
        """Get doctor by ID"""
        try:
            return Doctor.query.get(doctor_id)
        except Exception as e:
            raise Exception(f"Error fetching doctor: {str(e)}")
    
    @staticmethod
    def add_doctor(name, email, password, specialization, department, qualification=None, experience_years=0, phone=None):
        """
        Add a new doctor
        Returns: (success: bool, message: str, doctor: Doctor or None)
        """
        try:
            # Register user first
            success, message, user = AuthService.register_user(
                name=name,
                email=email,
                password=password,
                role='doctor',
                specialization=specialization,
                department=department,
                qualification=qualification,
                experience_years=experience_years,
                phone=phone
            )
            
            if not success:
                return False, message, None
            
            # Get the created doctor
            doctor = Doctor.query.filter_by(user_id=user.id).first()
            return True, "Doctor added successfully", doctor
            
        except Exception as e:
            return False, f"Error adding doctor: {str(e)}", None
    
    @staticmethod
    def update_doctor(doctor_id, specialization=None, department=None, qualification=None, experience_years=None, phone=None, is_active=None):
        """
        Update doctor information
        Returns: (success: bool, message: str, doctor: Doctor or None)
        """
        try:
            doctor = Doctor.query.get(doctor_id)
            if not doctor:
                return False, "Doctor not found", None
            
            if specialization:
                doctor.specialization = specialization
            if department:
                doctor.department = department
            if qualification is not None:
                doctor.qualification = qualification
            if experience_years is not None:
                doctor.experience_years = experience_years
            if phone is not None:
                doctor.phone = phone
            if is_active is not None:
                doctor.is_active = is_active
            
            doctor.updated_at = datetime.utcnow()
            db.session.commit()
            
            return True, "Doctor updated successfully", doctor
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error updating doctor: {str(e)}", None
    
    @staticmethod
    def delete_doctor(doctor_id):
        """
        Delete a doctor (soft delete by setting is_active=False)
        Returns: (success: bool, message: str)
        """
        try:
            doctor = Doctor.query.get(doctor_id)
            if not doctor:
                return False, "Doctor not found"
            
            # Soft delete
            doctor.is_active = False
            doctor.updated_at = datetime.utcnow()
            db.session.commit()
            
            return True, "Doctor deactivated successfully"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error deleting doctor: {str(e)}"
    
    @staticmethod
    def get_all_patients():
        """Get all patients"""
        try:
            return Patient.query.all()
        except Exception as e:
            raise Exception(f"Error fetching patients: {str(e)}")
    
    @staticmethod
    def get_all_appointments():
        """Get all appointments"""
        try:
            return Appointment.query.order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).all()
        except Exception as e:
            raise Exception(f"Error fetching appointments: {str(e)}")

    @staticmethod
    def update_appointment_status(appointment_id, status, notes=None):
        """
        Admin updates any appointment status (no ownership restriction).
        Returns: (success: bool, message: str, appointment: Appointment or None)
        """
        try:
            appointment = Appointment.query.get(appointment_id)
            if not appointment:
                return False, "Appointment not found", None

            if status not in ('pending', 'completed', 'cancelled'):
                return False, "Invalid status value", None

            appointment.status = status
            if notes is not None:
                appointment.notes = notes
            appointment.updated_at = datetime.utcnow()

            db.session.commit()
            return True, "Appointment status updated successfully", appointment

        except Exception as e:
            db.session.rollback()
            return False, f"Error updating appointment: {str(e)}", None
