"""
Patient Service
Handles patient-specific business logic
"""
from models import Patient, Doctor, Appointment, db
from datetime import datetime, date, time
from sqlalchemy.exc import IntegrityError


class PatientService:
    """Service for patient operations"""
    
    @staticmethod
    def get_patient_by_user_id(user_id):
        """Get patient by user ID"""
        try:
            return Patient.query.filter_by(user_id=user_id).first()
        except Exception as e:
            raise Exception(f"Error fetching patient: {str(e)}")
    
    @staticmethod
    def get_patient_appointments(patient_id):
        """Get appointments for a patient"""
        try:
            return Appointment.query.filter_by(patient_id=patient_id)\
                .order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).all()
        except Exception as e:
            raise Exception(f"Error fetching appointments: {str(e)}")
    
    @staticmethod
    def get_available_doctors():
        """Get all active & available doctors"""
        try:
            return Doctor.query.filter_by(is_active=True, status='available').all()
        except Exception as e:
            raise Exception(f"Error fetching doctors: {str(e)}")

    @staticmethod
    def get_all_active_doctors():
        """Get all active doctors (for patient-facing views, includes any status)"""
        try:
            return Doctor.query.filter_by(is_active=True).all()
        except Exception as e:
            raise Exception(f"Error fetching doctors: {str(e)}")

    @staticmethod
    def get_departments():
        """Get list of distinct departments"""
        try:
            results = db.session.query(Doctor.department).filter_by(is_active=True).distinct().all()
            return [r[0] for r in results if r[0]]
        except Exception as e:
            raise Exception(f"Error fetching departments: {str(e)}")

    @staticmethod
    def get_doctors_by_department(department):
        """Get available doctors in a department (patient-facing)"""
        try:
            return Doctor.query.filter_by(
                is_active=True, department=department
            ).all()
        except Exception as e:
            raise Exception(f"Error fetching doctors: {str(e)}")
    
    @staticmethod
    def book_appointment(patient_id, doctor_id, appointment_date, appointment_time, reason=None):
        """
        Book a new appointment
        Returns: (success: bool, message: str, appointment: Appointment or None)
        """
        try:
            # Validate doctor exists and is active
            doctor = Doctor.query.get(doctor_id)
            if not doctor or not doctor.is_active:
                return False, "Doctor not found or inactive", None

            if doctor.status == 'call_off':
                return False, f"Dr. {doctor.user.name} is on call off today. Please choose another doctor.", None

            if doctor.status == 'leave':
                return False, f"Dr. {doctor.user.name} is on leave. Please choose another doctor.", None
            
            # Validate patient exists
            patient = Patient.query.get(patient_id)
            if not patient:
                return False, "Patient not found", None
            
            # Parse date and time
            try:
                appt_date = datetime.strptime(appointment_date, '%Y-%m-%d').date()
                appt_time = datetime.strptime(appointment_time, '%H:%M').time()
            except ValueError:
                return False, "Invalid date or time format. Use YYYY-MM-DD and HH:MM", None
            
            # Check if appointment is in the past
            if appt_date < date.today():
                return False, "Cannot book appointments in the past", None
            
            if appt_date == date.today() and appt_time < datetime.now().time():
                return False, "Cannot book appointments in the past", None
            
            # Check for conflicts
            existing = Appointment.query.filter_by(
                doctor_id=doctor_id,
                appointment_date=appt_date,
                appointment_time=appt_time,
                status='pending'
            ).first()
            
            if existing:
                return False, "This time slot is already booked. Please choose another time", None
            
            # Create appointment
            appointment = Appointment(
                patient_id=patient_id,
                doctor_id=doctor_id,
                appointment_date=appt_date,
                appointment_time=appt_time,
                reason=reason,
                status='pending'
            )
            
            db.session.add(appointment)
            db.session.commit()

            # Send SMS confirmation
            try:
                from services.sms_service import SMSService
                if patient.phone:
                    SMSService.send_appointment_confirmation(
                        phone=patient.phone,
                        patient_name=patient.user.name if patient.user else 'Patient',
                        doctor_name=doctor.user.name if doctor.user else 'Doctor',
                        dept=doctor.department,
                        date=str(appt_date),
                        time=appointment_time
                    )
            except Exception:
                pass  # SMS failure should not block booking
            
            return True, "Appointment booked successfully", appointment
            
        except IntegrityError:
            db.session.rollback()
            return False, "Appointment conflict: This time slot is already booked", None
        except Exception as e:
            db.session.rollback()
            return False, f"Error booking appointment: {str(e)}", None
