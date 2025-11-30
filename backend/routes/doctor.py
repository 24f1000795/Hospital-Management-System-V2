from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Doctor, Appointment, Treatment, DoctorAvailability, Patient
from datetime import datetime, timedelta, date

doctor_bp = Blueprint('doctor', __name__)


def doctor_required(fn):
    """Decorator to check if user is a doctor"""
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != 'doctor':
            return jsonify({'error': 'Doctor access required'}), 403
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


@doctor_bp.route('/dashboard', methods=['GET'])
@doctor_required
def dashboard():
    """Get doctor dashboard data"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        if not doctor:
            return jsonify({'error': 'Doctor profile not found'}), 404
        
        today = date.today()
        week_end = today + timedelta(days=7)
        
        # Get upcoming appointments
        upcoming = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date >= today,
            Appointment.appointment_date <= week_end,
            Appointment.status == 'Booked'
        ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
        
        # Get today's appointments
        today_appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date == today
        ).all()
        
        # Get total patients
        total_patients = db.session.query(Appointment.patient_id).filter(
            Appointment.doctor_id == doctor.id
        ).distinct().count()
        
        # Get completed appointments count
        completed_count = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.status == 'Completed'
        ).count()
        
        return jsonify({
            'upcoming_appointments': [apt.to_dict() for apt in upcoming],
            'today_appointments': [apt.to_dict() for apt in today_appointments],
            'total_patients': total_patients,
            'completed_appointments': completed_count
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/appointments', methods=['GET'])
@doctor_required
def get_appointments():
    """Get all appointments for logged-in doctor"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        status = request.args.get('status')
        appointments = Appointment.query.filter_by(doctor_id=doctor.id)
        
        if status:
            appointments = appointments.filter_by(status=status)
        
        appointments = appointments.order_by(
            Appointment.appointment_date.desc(),
            Appointment.appointment_time.desc()
        ).all()
        
        return jsonify([apt.to_dict() for apt in appointments]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/appointments/<int:appointment_id>/complete', methods=['POST'])
@doctor_required
def complete_appointment(appointment_id):
    """Mark appointment as completed and add treatment"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        if appointment.doctor_id != doctor.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        if not data.get('diagnosis'):
            return jsonify({'error': 'Diagnosis is required'}), 400
        
        # Update appointment status
        appointment.status = 'Completed'
        
        # Create treatment record
        treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=data['diagnosis'],
            prescription=data.get('prescription'),
            notes=data.get('notes'),
            next_visit_date=datetime.strptime(data['next_visit_date'], '%Y-%m-%d').date() if data.get('next_visit_date') else None
        )
        db.session.add(treatment)
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment completed successfully',
            'treatment': treatment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/appointments/<int:appointment_id>/cancel', methods=['POST'])
@doctor_required
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        if appointment.doctor_id != doctor.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        appointment.status = 'Cancelled'
        db.session.commit()
        
        return jsonify({'message': 'Appointment cancelled successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/patients', methods=['GET'])
@doctor_required
def get_patients():
    """Get all patients assigned to this doctor"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        # Get unique patient IDs from appointments
        patient_ids = db.session.query(Appointment.patient_id).filter(
            Appointment.doctor_id == doctor.id
        ).distinct().all()
        
        patient_ids = [p[0] for p in patient_ids]
        patients = Patient.query.filter(Patient.id.in_(patient_ids)).all()
        
        return jsonify([patient.to_dict() for patient in patients]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/patients/<int:patient_id>/history', methods=['GET'])
@doctor_required
def get_patient_history(patient_id):
    """Get treatment history for a specific patient"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        appointments = Appointment.query.filter(
            Appointment.patient_id == patient_id,
            Appointment.doctor_id == doctor.id,
            Appointment.status == 'Completed'
        ).order_by(Appointment.appointment_date.desc()).all()
        
        history = []
        for apt in appointments:
            apt_dict = apt.to_dict()
            if apt.treatment:
                apt_dict['treatment'] = apt.treatment.to_dict()
            history.append(apt_dict)
        
        return jsonify(history), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/availability', methods=['GET'])
@doctor_required
def get_availability():
    """Get doctor's availability for next 7 days"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        today = date.today()
        week_end = today + timedelta(days=7)
        
        availability = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor.id,
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= week_end
        ).order_by(DoctorAvailability.date).all()
        
        return jsonify([avail.to_dict() for avail in availability]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/availability', methods=['POST'])
@doctor_required
def set_availability():
    """Set availability for specific dates"""
    try:
        user_id = get_jwt_identity()
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        
        data = request.get_json()
        availabilities = data.get('availability', [])
        
        for avail in availabilities:
            avail_date = datetime.strptime(avail['date'], '%Y-%m-%d').date()
            start_time = datetime.strptime(avail['start_time'], '%H:%M').time()
            end_time = datetime.strptime(avail['end_time'], '%H:%M').time()
            
            # Check if availability already exists
            existing = DoctorAvailability.query.filter_by(
                doctor_id=doctor.id,
                date=avail_date
            ).first()
            
            if existing:
                existing.start_time = start_time
                existing.end_time = end_time
                existing.is_available = avail.get('is_available', True)
            else:
                new_avail = DoctorAvailability(
                    doctor_id=doctor.id,
                    date=avail_date,
                    start_time=start_time,
                    end_time=end_time,
                    is_available=avail.get('is_available', True)
                )
                db.session.add(new_avail)
        
        db.session.commit()
        
        return jsonify({'message': 'Availability updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500