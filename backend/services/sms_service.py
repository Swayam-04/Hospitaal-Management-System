"""
SMS Service (Stub)
Ready for Twilio/MSG91 integration. Set SMS_ENABLED=True in config to activate.
"""
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class SMSService:
    """SMS notification service — stub implementation"""
    
    @staticmethod
    def _send(phone: str, message: str) -> bool:
        """
        Internal send method.
        Replace this with actual Twilio/MSG91 API call when SMS_ENABLED=True.
        """
        try:
            from config import Config
            if getattr(Config, 'SMS_ENABLED', False):
                # TODO: Replace with real SMS provider
                # from twilio.rest import Client
                # client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
                # client.messages.create(to=phone, from_=Config.SMS_SENDER_ID, body=message)
                logger.info(f"[SMS SENT] To: {phone} | Message: {message}")
                return True
            else:
                # Stub mode — just log
                logger.info(f"[SMS STUB] To: +91{phone} | {message}")
                print(f"\n📱 [SMS NOTIFICATION] To: +91{phone}\n   {message}\n")
                return True
        except Exception as e:
            logger.error(f"SMS send failed: {e}")
            return False

    @staticmethod
    def send_appointment_confirmation(phone: str, patient_name: str, doctor_name: str, dept: str, date: str, time: str) -> bool:
        """Send appointment booking confirmation SMS"""
        message = (
            f"Dear {patient_name}, your appointment with Dr. {doctor_name} "
            f"({dept}) is confirmed for {date} at {time}. "
            f"Please arrive 15 mins early. - MediCare HMS"
        )
        return SMSService._send(phone, message)

    @staticmethod
    def send_appointment_cancellation(phone: str, patient_name: str, doctor_name: str, date: str) -> bool:
        """Send appointment cancellation SMS"""
        message = (
            f"Dear {patient_name}, your appointment with Dr. {doctor_name} "
            f"on {date} has been cancelled. Please rebook at your convenience. - MediCare HMS"
        )
        return SMSService._send(phone, message)

    @staticmethod
    def send_appointment_completion(phone: str, patient_name: str, doctor_name: str) -> bool:
        """Send appointment completion SMS"""
        message = (
            f"Dear {patient_name}, your appointment with Dr. {doctor_name} "
            f"has been marked complete. Thank you for visiting MediCare HMS. Get well soon!"
        )
        return SMSService._send(phone, message)

    @staticmethod
    def send_leave_approval(phone: str, doctor_name: str, leave_date: str, approved: bool) -> bool:
        """Notify doctor of leave approval/rejection"""
        status = "APPROVED" if approved else "REJECTED"
        message = (
            f"Dear Dr. {doctor_name}, your leave request for {leave_date} "
            f"has been {status} by admin. - MediCare HMS"
        )
        return SMSService._send(phone, message)

    @staticmethod
    def send_payment_confirmation(phone: str, patient_name: str, amount: float, txn_id: str) -> bool:
        """Send payment receipt SMS"""
        message = (
            f"Dear {patient_name}, payment of Rs.{amount:.0f} received successfully. "
            f"Txn ID: {txn_id}. Thank you! - MediCare HMS"
        )
        return SMSService._send(phone, message)
