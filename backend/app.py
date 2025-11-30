from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from config import Config
from models import db, User, Department
from celery_config import make_celery
from cache import init_cache
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    jwt = JWTManager(app)
    mail = Mail(app)
    
    # Initialize cache
    init_cache(app)
    
    # Create instance folder if it doesn't exist
    instance_path = os.path.join(app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', ''))
    instance_dir = os.path.dirname(instance_path)
    if not os.path.exists(instance_dir):
        os.makedirs(instance_dir)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        initialize_data()
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.doctor import doctor_bp
    from routes.patient import patient_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(doctor_bp, url_prefix='/api/doctor')
    app.register_blueprint(patient_bp, url_prefix='/api/patient')
    
    @app.route('/')
    def index():
        return {'message': 'Hospital Management System API', 'status': 'running'}
    
    @app.route('/api/health')
    def health():
        return {'status': 'healthy'}
    
    return app


def initialize_data():
    """Initialize admin user and departments"""
    
    # Create admin if not exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@hospital.com',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        print("Admin user created: username='admin', password='admin123'")
    
    # Create default departments if not exist
    departments_data = [
        {'name': 'Cardiology', 'description': 'Heart and cardiovascular system'},
        {'name': 'Neurology', 'description': 'Brain and nervous system'},
        {'name': 'Orthopedics', 'description': 'Bones, joints, and muscles'},
        {'name': 'Pediatrics', 'description': 'Medical care for children'},
        {'name': 'General Medicine', 'description': 'General health and common illnesses'},
        {'name': 'Dermatology', 'description': 'Skin, hair, and nails'},
        {'name': 'ENT', 'description': 'Ear, Nose, and Throat'},
        {'name': 'Gynecology', 'description': 'Women\'s health'},
    ]
    
    for dept_data in departments_data:
        dept = Department.query.filter_by(name=dept_data['name']).first()
        if not dept:
            dept = Department(**dept_data)
            db.session.add(dept)
    
    db.session.commit()
    print("Database initialized successfully!")


if __name__ == '__main__':
    app = create_app()
    celery = make_celery(app)
    app.run(debug=True, port=5000)