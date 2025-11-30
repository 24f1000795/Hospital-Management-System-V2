from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Doctor, Patient, Appointment, Department, DoctorAvailability
from datetime import datetime
from cache import cache_result, invalidate_cache

admin_bp = Blueprint('admin', __name__)


def admin_required(fn):
    """Decorator to check if user is admin"""
    @jwt_required()
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
@cache_result('admin:dashboard', expiry=60)  # Cache for 1 minute
def dashboard():
    """Get admin dashboard statistics"""
    try:
        total_doctors = Doctor.query.count()
        total_patients = Patient.query.count()
        total_appointments = Appointment.query.count()
        pending_appointments = Appointment.query.filter_by(status='Booked').count()
        completed_appointments = Appointment.query.filter_by(status='Completed').count()
        
        return jsonify({
            'total_doctors': total_doctors,
            'total_patients': total_patients,
            'total_appointments': total_appointments,
            'pending_appointments': pending_appointments,
            'completed_appointments': completed_appointments
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors', methods=['GET'])
@admin_required
def get_doctors():
    """Get all doctors"""
    try:
        search = request.args.get('search', '')
        
        # Create cache key based on search parameter
        from cache import get_cache, set_cache
        cache_key = f"admin:doctors:search:{search}"
        
        # Try to get from cache
        cached_data = get_cache(cache_key)
        if cached_data:
            return jsonify(cached_data), 200
        
        doctors = Doctor.query.join(User).filter(User.is_active == True)
        
        if search:
            doctors = doctors.filter(
                (Doctor.full_name.ilike(f'%{search}%')) |
                (Doctor.specialization.ilike(f'%{search}%'))
            )
        
        doctors = doctors.all()
        result = [doctor.to_dict() for doctor in doctors]
        
        # Store in cache for 5 minutes
        set_cache(cache_key, result, expiry=300)
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors', methods=['POST'])
@admin_required
def create_doctor():
    """Create a new doctor"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['username', 'email', 'password', 'full_name', 'specialization', 'department_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if username or email already exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        # Create user
        user = User(
            username=data['username'],
            email=data['email'],
            role='doctor'
        )
        user.set_password(data['password'])
        db.session.add(user)
        db.session.flush()
        
        # Create doctor profile
        doctor = Doctor(
            user_id=user.id,
            department_id=data['department_id'],
            full_name=data['full_name'],
            specialization=data['specialization'],
            phone=data.get('phone'),
            qualification=data.get('qualification'),
            experience_years=data.get('experience_years'),
            consultation_fee=data.get('consultation_fee', 0.0)
        )
        db.session.add(doctor)
        db.session.commit()
        
        # Invalidate doctors cache
        invalidate_cache('admin:doctors')
        
        return jsonify({
            'message': 'Doctor created successfully',
            'doctor': doctor.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors/<int:doctor_id>', methods=['PUT'])
@admin_required
def update_doctor(doctor_id):
    """Update doctor details"""
    try:
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return jsonify({'error': 'Doctor not found'}), 404
        
        data = request.get_json()
        
        # Update doctor fields
        if 'full_name' in data:
            doctor.full_name = data['full_name']
        if 'specialization' in data:
            doctor.specialization = data['specialization']
        if 'department_id' in data:
            doctor.department_id = data['department_id']
        if 'phone' in data:
            doctor.phone = data['phone']
        if 'qualification' in data:
            doctor.qualification = data['qualification']
        if 'experience_years' in data:
            doctor.experience_years = data['experience_years']
        if 'consultation_fee' in data:
            doctor.consultation_fee = data['consultation_fee']
        
        # Update user email if provided
        if 'email' in data:
            user = User.query.get(doctor.user_id)
            # Check if email is already used by another user
            existing = User.query.filter_by(email=data['email']).first()
            if existing and existing.id != user.id:
                return jsonify({'error': 'Email already exists'}), 400
            user.email = data['email']
        
        db.session.commit()
        
        # Invalidate doctors cache
        invalidate_cache('admin:doctors')
        
        return jsonify({
            'message': 'Doctor updated successfully',
            'doctor': doctor.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors/<int:doctor_id>', methods=['DELETE'])
@admin_required
def delete_doctor(doctor_id):
    """Delete/deactivate a doctor"""
    try:
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return jsonify({'error': 'Doctor not found'}), 404
        
        # Deactivate user instead of deleting
        user = User.query.get(doctor.user_id)
        user.is_active = False
        db.session.commit()
        
        return jsonify({'message': 'Doctor deactivated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/patients', methods=['GET'])
@admin_required
def get_patients():
    """Get all patients"""
    try:
        search = request.args.get('search', '')
        patients = Patient.query.join(User).filter(User.is_active == True)
        
        if search:
            patients = patients.filter(
                (Patient.full_name.ilike(f'%{search}%')) |
                (Patient.phone.ilike(f'%{search}%'))
            )
        
        patients = patients.all()
        return jsonify([patient.to_dict() for patient in patients]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/patients/<int:patient_id>', methods=['PUT'])
@admin_required
def update_patient(patient_id):
    """Update patient details"""
    try:
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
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
            'message': 'Patient updated successfully',
            'patient': patient.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/patients/<int:patient_id>', methods=['DELETE'])
@admin_required
def delete_patient(patient_id):
    """Delete/deactivate a patient"""
    try:
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        user = User.query.get(patient.user_id)
        user.is_active = False
        db.session.commit()
        
        return jsonify({'message': 'Patient deactivated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/appointments', methods=['GET'])
@admin_required
def get_appointments():
    """Get all appointments"""
    try:
        status = request.args.get('status')
        appointments = Appointment.query
        
        if status:
            appointments = appointments.filter_by(status=status)
        
        appointments = appointments.order_by(Appointment.appointment_date.desc()).all()
        return jsonify([apt.to_dict() for apt in appointments]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/departments', methods=['GET'])
# @admin_required
def get_departments():
    """Get all departments"""
    try:
        departments = Department.query.all()
        return jsonify([dept.to_dict() for dept in departments]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/departments', methods=['POST'])
@admin_required
def create_department():
    """Create a new department"""
    try:
        data = request.get_json()
        
        if not data.get('name'):
            return jsonify({'error': 'Department name is required'}), 400
        
        if Department.query.filter_by(name=data['name']).first():
            return jsonify({'error': 'Department already exists'}), 400
        
        department = Department(
            name=data['name'],
            description=data.get('description')
        )
        db.session.add(department)
        db.session.commit()
        
        return jsonify({
            'message': 'Department created successfully',
            'department': department.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500