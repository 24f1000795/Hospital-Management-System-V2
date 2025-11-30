from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Doctor, Patient, Appointment, Treatment, Department, DoctorAvailability
from datetime import datetime, date, timedelta
import csv
import io

patient_bp = Blueprint('patient', __name__)


def patient_required(fn):
    """Decorator to check if user is a patient"""
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != 'patient':
            return jsonify({'error': 'Patient access required'}), 403
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


@patient_bp.route('/dashboard', methods=['GET'])
@patient_required
def dashboard():
    """Get patient dashboard data"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        if not patient:
            return jsonify({'error': 'Patient profile not found'}), 404
        
        # Get upcoming appointments
        today = date.today()
        upcoming = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            Appointment.appointment_date >= today,
            Appointment.status == 'Booked'
        ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
        
        # Get recent appointments
        recent = Appointment.query.filter(
            Appointment.patient_id == patient.id
        ).order_by(Appointment.appointment_date.desc()).limit(5).all()
        
        # Get all departments
        departments = Department.query.all()
        
        return jsonify({
            'upcoming_appointments': [apt.to_dict() for apt in upcoming],
            'recent_appointments': [apt.to_dict() for apt in recent],
            'departments': [dept.to_dict() for dept in departments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/profile', methods=['PUT'])
@patient_required
def update_profile():
    """Update patient profile"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        if not patient:
            return jsonify({'error': 'Patient profile not found'}), 404
        
        data = request.get_json()
        
        if 'full_name' in data:
            patient.full_name = data['full_name']
        if 'phone' in data:
            patient.phone = data['phone']
        if 'date_of_birth' in data:
            patient.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
        if 'gender' in data:
            patient.gender = data['gender']
        if 'address' in data:
            patient.address = data['address']
        if 'blood_group' in data:
            patient.blood_group = data['blood_group']
        if 'emergency_contact' in data:
            patient.emergency_contact = data['emergency_contact']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'patient': patient.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/departments', methods=['GET'])
def get_departments():
    """Get all departments - Public endpoint for searching"""
    try:
        departments = Department.query.all()
        return jsonify([dept.to_dict() for dept in departments]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/doctors', methods=['GET'])
@patient_required
def search_doctors():
    """Search doctors by specialization or name"""
    try:
        search = request.args.get('search', '')
        department_id = request.args.get('department_id')
        
        query = Doctor.query.join(User).filter(User.is_active == True)
        
        if department_id:
            query = query.filter(Doctor.department_id == department_id)
        
        if search:
            query = query.filter(
                (Doctor.full_name.ilike(f'%{search}%')) |
                (Doctor.specialization.ilike(f'%{search}%'))
            )
        
        doctors = query.all()
        
        # Get availability for next 7 days for each doctor
        today = date.today()
        week_end = today + timedelta(days=7)
        
        result = []
        for doctor in doctors:
            doctor_dict = doctor.to_dict()
            availability = DoctorAvailability.query.filter(
                DoctorAvailability.doctor_id == doctor.id,
                DoctorAvailability.date >= today,
                DoctorAvailability.date <= week_end,
                DoctorAvailability.is_available == True
            ).all()
            doctor_dict['availability'] = [avail.to_dict() for avail in availability]
            result.append(doctor_dict)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/doctors/<int:doctor_id>/availability', methods=['GET'])
@patient_required
def get_doctor_availability(doctor_id):
    """Get specific doctor's availability"""
    try:
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return jsonify({'error': 'Doctor not found'}), 404
        
        today = date.today()
        week_end = today + timedelta(days=7)
        
        availability = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor_id,
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= week_end,
            DoctorAvailability.is_available == True
        ).order_by(DoctorAvailability.date).all()
        
        return jsonify([avail.to_dict() for avail in availability]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/appointments', methods=['POST'])
@patient_required
def book_appointment():
    """Book a new appointment"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        data = request.get_json()
        
        if not data.get('doctor_id') or not data.get('appointment_date') or not data.get('appointment_time'):
            return jsonify({'error': 'Doctor, date and time are required'}), 400
        
        appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
        appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
        
        # Check if doctor is available
        availability = DoctorAvailability.query.filter_by(
            doctor_id=data['doctor_id'],
            date=appointment_date,
            is_available=True
        ).first()
        
        if not availability:
            return jsonify({'error': 'Doctor is not available on this date'}), 400
        
        # Check if time slot is within availability
        if appointment_time < availability.start_time or appointment_time > availability.end_time:
            return jsonify({'error': 'Selected time is outside doctor\'s available hours'}), 400
        
        # Check for existing appointment at same time
        existing = Appointment.query.filter_by(
            doctor_id=data['doctor_id'],
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status='Booked'
        ).first()
        
        if existing:
            return jsonify({'error': 'This time slot is already booked'}), 400
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=data['doctor_id'],
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=data.get('reason'),
            status='Booked'
        )
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment booked successfully',
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/appointments', methods=['GET'])
@patient_required
def get_appointments():
    """Get all appointments for logged-in patient"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        status = request.args.get('status')
        appointments = Appointment.query.filter_by(patient_id=patient.id)
        
        if status:
            appointments = appointments.filter_by(status=status)
        
        appointments = appointments.order_by(
            Appointment.appointment_date.desc(),
            Appointment.appointment_time.desc()
        ).all()
        
        result = []
        for apt in appointments:
            apt_dict = apt.to_dict()
            if apt.treatment:
                apt_dict['treatment'] = apt.treatment.to_dict()
            result.append(apt_dict)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/appointments/<int:appointment_id>', methods=['DELETE'])
@patient_required
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        if appointment.patient_id != patient.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        if appointment.status != 'Booked':
            return jsonify({'error': 'Can only cancel booked appointments'}), 400
        
        appointment.status = 'Cancelled'
        db.session.commit()
        
        return jsonify({'message': 'Appointment cancelled successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/appointments/<int:appointment_id>', methods=['PUT'])
@patient_required
def reschedule_appointment(appointment_id):
    """Reschedule an appointment"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        if appointment.patient_id != patient.id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        if appointment.status != 'Booked':
            return jsonify({'error': 'Can only reschedule booked appointments'}), 400
        
        data = request.get_json()
        new_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
        new_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
        
        # Check availability
        availability = DoctorAvailability.query.filter_by(
            doctor_id=appointment.doctor_id,
            date=new_date,
            is_available=True
        ).first()
        
        if not availability:
            return jsonify({'error': 'Doctor is not available on this date'}), 400
        
        # Check for conflicts
        existing = Appointment.query.filter(
            Appointment.id != appointment_id,
            Appointment.doctor_id == appointment.doctor_id,
            Appointment.appointment_date == new_date,
            Appointment.appointment_time == new_time,
            Appointment.status == 'Booked'
        ).first()
        
        if existing:
            return jsonify({'error': 'This time slot is already booked'}), 400
        
        appointment.appointment_date = new_date
        appointment.appointment_time = new_time
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment rescheduled successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/treatment-history', methods=['GET'])
@patient_required
def get_treatment_history():
    """Get complete treatment history"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        appointments = Appointment.query.filter(
            Appointment.patient_id == patient.id,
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


@patient_bp.route('/export-treatments', methods=['POST'])
@patient_required
def trigger_export_treatments():
    """Trigger async CSV export job"""
    try:
        from tasks import export_patient_treatments_csv
        
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        # Trigger async task
        task = export_patient_treatments_csv.delay(patient.id)
        
        return jsonify({
            'message': 'Export job started. You will be notified when it completes.',
            'task_id': task.id
        }), 202
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@patient_bp.route('/export-treatments', methods=['GET'])
@patient_required
def export_treatments():
    """Export treatment history as CSV (synchronous for immediate download)"""
    try:
        user_id = get_jwt_identity()
        patient = Patient.query.filter_by(user_id=user_id).first()
        
        appointments = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            Appointment.status == 'Completed'
        ).order_by(Appointment.appointment_date.desc()).all()
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Patient ID', 'Patient Name', 'Doctor Name', 'Specialization',
            'Appointment Date', 'Diagnosis', 'Prescription', 'Notes', 'Next Visit'
        ])
        
        # Write data
        for apt in appointments:
            if apt.treatment:
                writer.writerow([
                    patient.id,
                    patient.full_name,
                    apt.doctor.full_name,
                    apt.doctor.specialization,
                    apt.appointment_date,
                    apt.treatment.diagnosis,
                    apt.treatment.prescription or '',
                    apt.treatment.notes or '',
                    apt.treatment.next_visit_date or ''
                ])
        
        # Prepare file for download
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'treatment_history_{patient.id}.csv'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500