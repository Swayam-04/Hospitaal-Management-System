"""
Payment Routes
Handles payment gateway stub for appointments
"""
import uuid
import os
import razorpay
import os
import razorpay
from flask import Blueprint, request, render_template, redirect, url_for, flash, session, jsonify
from services.auth_service import AuthService
from models import Appointment, Payment, db
from datetime import datetime

payment_bp = Blueprint('payment', __name__, url_prefix='/payment')

# Initialize Razorpay Client
razorpay_key_id = os.environ.get("RAZORPAY_KEY_ID", "rzp_test_dummy_key_12345")
razorpay_key_secret = os.environ.get("RAZORPAY_KEY_SECRET", "dummy_secret_abc123")
try:
    razorpay_client = razorpay.Client(auth=(razorpay_key_id, razorpay_key_secret))
except Exception:
    razorpay_client = None


def require_login():
    user = AuthService.get_current_user()
    if not user:
        flash('Please login to continue', 'error')
        return redirect(url_for('auth.login'))
    return None


@payment_bp.route('/checkout/<int:appointment_id>', methods=['GET'])
def checkout(appointment_id):
    """Show payment checkout page"""
    check = require_login()
    if check:
        return check
    try:
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            flash('Appointment not found', 'error')
            return redirect(url_for('patient.appointments'))
        # Check if already paid
        if hasattr(appointment, 'payment') and appointment.payment and appointment.payment.status == 'success':
            flash('This appointment is already paid', 'info')
            return redirect(url_for('patient.appointments'))
        consultation_fee = 500.0
        return render_template('payment/checkout.html',
                               appointment=appointment,
                               amount=consultation_fee)
    except Exception as e:
        flash(f'Error loading payment: {str(e)}', 'error')
        return redirect(url_for('patient.appointments'))


@payment_bp.route('/process', methods=['POST'])
def process_payment():
    """Process payment (stub — always succeeds in dev mode)"""
    check = require_login()
    if check:
        return check
    try:
        appointment_id = int(request.form.get('appointment_id', 0))
        payment_method = request.form.get('payment_method', 'card')
        amount = float(request.form.get('amount', 500.0))

        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            flash('Appointment not found', 'error')
            return redirect(url_for('patient.appointments'))

        # Generate stub transaction ID
        txn_id = f"TXN{uuid.uuid4().hex[:12].upper()}"

        # Check existing payment record
        payment = Payment.query.filter_by(appointment_id=appointment_id).first()
        if payment:
            payment.status = 'success'
            payment.method = payment_method
            payment.transaction_id = txn_id
            payment.paid_at = datetime.utcnow()
        else:
            payment = Payment(
                appointment_id=appointment_id,
                amount=amount,
                method=payment_method,
                status='success',
                transaction_id=txn_id,
                paid_at=datetime.utcnow()
            )
            db.session.add(payment)

        db.session.commit()

        # SMS confirmation
        try:
            from services.sms_service import SMSService
            if appointment.patient and appointment.patient.phone:
                SMSService.send_payment_confirmation(
                    phone=appointment.patient.phone,
                    patient_name=appointment.patient.user.name if appointment.patient.user else 'Patient',
                    amount=amount,
                    txn_id=txn_id
                )
        except Exception:
            pass

        return redirect(url_for('payment.success',
                                appointment_id=appointment_id,
                                txn_id=txn_id,
                                amount=int(amount)))
    except Exception as e:
        flash(f'Payment failed: {str(e)}', 'error')
        return redirect(url_for('patient.appointments'))


@payment_bp.route('/success')
def success():
    """Payment success page"""
    check = require_login()
    if check:
        return check
    appointment_id = request.args.get('appointment_id')
    txn_id = request.args.get('txn_id', 'N/A')
    amount = request.args.get('amount', '500')
    appointment = None
    if appointment_id:
        appointment = Appointment.query.get(int(appointment_id))
    return render_template('payment/success.html',
                           appointment=appointment,
                           txn_id=txn_id,
                           amount=amount)


@payment_bp.route('/failed')
def failed():
    """Payment failed page"""
    return render_template('payment/failed.html')


@payment_bp.route('/receipt/<int:appointment_id>')
def receipt(appointment_id):
    """Generate printable invoice receipt"""
    check = require_login()
    if check: return check
    
    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        flash('Appointment not found', 'error')
        return redirect(url_for('patient.appointments'))
        
    if appointment.payment_status != 'Paid':
        flash('Payment has not been completed for this appointment', 'warning')
        return redirect(url_for('patient.appointments'))
        
    payment = appointment.payment
    return render_template('payment/receipt.html', appointment=appointment, payment=payment)


# ── Razorpay API Integration ───────────────────────────────────────────────

@payment_bp.route('/create-payment', methods=['POST'])
def create_payment():
    """Create a Razorpay order before frontend checkout"""
    check = require_login()
    if check: return check
    try:
        data = request.get_json()
        appointment_id = data.get('appointment_id')
        amount = data.get('amount', 500)
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'success': False, 'message': 'Appointment not found'}), 404
            
        order_amount = int(float(amount) * 100) # convert to paise
        order_currency = 'INR'
        
        if razorpay_client:
            try:
                order = razorpay_client.order.create({
                    'amount': order_amount,
                    'currency': order_currency,
                    'payment_capture': '1'
                })
            except razorpay.errors.AuthenticationError:
                return jsonify({'success': False, 'message': 'Razorpay authentication failed. Verify API keys.'}), 401
                
            appointment.razorpay_order_id = order['id']
            db.session.commit()
            
            return jsonify({
                'success': True,
                'order_id': order['id'],
                'amount': order_amount,
                'currency': order_currency,
                'key': razorpay_key_id,
                'name': 'MediCare HMS',
                'description': 'Doctor Appointment Payment',
                'prefill': {
                    'name': appointment.patient.user.name if appointment.patient and appointment.patient.user else '',
                    'email': appointment.patient.user.email if appointment.patient and appointment.patient.user else '',
                    'contact': appointment.patient.phone if appointment.patient else ''
                }
            })
        else:
            return jsonify({'success': False, 'message': 'Razorpay not configured'}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@payment_bp.route('/verify-payment', methods=['POST'])
def verify_payment():
    """Verify Razorpay payment signature and update appointment"""
    check = require_login()
    if check: return check
    try:
        data = request.get_json()
        razorpay_payment_id = data.get('razorpay_payment_id')
        razorpay_order_id = data.get('razorpay_order_id')
        razorpay_signature = data.get('razorpay_signature')
        appointment_id = data.get('appointment_id')
        
        if razorpay_client:
            # Verify signature
            razorpay_client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })
            
            appointment = Appointment.query.get(appointment_id)
            if appointment:
                appointment.payment_status = 'Paid'
                appointment.razorpay_payment_id = razorpay_payment_id
                appointment.payment_time = datetime.utcnow()
                appointment.payment_method = 'Razorpay'
                
                payment = Payment.query.filter_by(appointment_id=appointment_id).first()
                if payment:
                    payment.status = 'success'
                    payment.transaction_id = razorpay_payment_id
                    payment.paid_at = datetime.utcnow()
                else:
                    payment = Payment(
                        appointment_id=appointment_id,
                        amount=500,
                        method='Razorpay',
                        status='success',
                        transaction_id=razorpay_payment_id,
                        paid_at=datetime.utcnow()
                    )
                    db.session.add(payment)
                
                db.session.commit()
                
                # SMS confirmation
                try:
                    from services.sms_service import SMSService
                    if appointment.patient and appointment.patient.phone:
                        SMSService.send_payment_confirmation(
                            phone=appointment.patient.phone,
                            patient_name=appointment.patient.user.name if appointment.patient.user else 'Patient',
                            amount=500,
                            txn_id=razorpay_payment_id
                        )
                except Exception:
                    pass
                
                return jsonify({'success': True, 'message': 'Payment verified successfully', 'txn_id': razorpay_payment_id})
        return jsonify({'success': False, 'message': 'Verification failed'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@payment_bp.route('/razorpay-webhook', methods=['POST'])
def razorpay_webhook():
    """Bonus: Webhook to automatically verify successful payments independently of frontend"""
    try:
        webhook_signature = request.headers.get('X-Razorpay-Signature')
        webhook_body = request.get_data().decode('utf-8')
        
        if razorpay_client:
            # We use RAZORPAY_KEY_SECRET directly here as the webhook secret
            razorpay_client.utility.verify_webhook_signature(webhook_body, webhook_signature, razorpay_key_secret)
            
            data = request.json
            event = data.get('event')
            
            if event == 'payment.captured':
                payment_entity = data['payload']['payment']['entity']
                order_id = payment_entity.get('order_id')
                txn_id = payment_entity.get('id')
                
                if order_id:
                    appointment = Appointment.query.filter_by(razorpay_order_id=order_id).first()
                    if appointment:
                        appointment.payment_status = 'Paid'
                        appointment.razorpay_payment_id = txn_id
                        appointment.payment_time = datetime.utcnow()
                        db.session.commit()
            return jsonify({'status': 'ok'}), 200
    except razorpay.errors.SignatureVerificationError:
        return jsonify({'error': 'Invalid signature'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
