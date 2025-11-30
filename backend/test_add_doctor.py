#!/usr/bin/env python
"""
Test adding a doctor directly via Python
Run this to see if the database and models are working correctly
"""

from app import create_app
from models import db, User, Doctor, Department

def test_add_doctor():
    app = create_app()
    
    with app.app_context():
        # Check if departments exist
        departments = Department.query.all()
        print(f"\n✓ Found {len(departments)} departments")
        
        if len(departments) == 0:
            print("✗ No departments found! Run init_departments.py first")
            return
        
        # Get first department
        dept = departments[0]
        print(f"  Using department: {dept.name}")
        
        # Check if test doctor already exists
        existing_user = User.query.filter_by(username='testdoctor').first()
        if existing_user:
            print("\n✗ Test doctor already exists (username: testdoctor)")
            print("  Delete it first or use a different username")
            return
        
        # Create test doctor
        print("\nCreating test doctor...")
        
        try:
            # Create user
            user = User(
                username='testdoctor',
                email='testdoctor@hospital.com',
                role='doctor'
            )
            user.set_password('doctor123')
            db.session.add(user)
            db.session.flush()
            
            print(f"  ✓ Created user (ID: {user.id})")
            
            # Create doctor profile
            doctor = Doctor(
                user_id=user.id,
                department_id=dept.id,
                full_name='Dr. Test Doctor',
                specialization='Cardiology',
                phone='1234567890',
                qualification='MBBS, MD',
                experience_years=5,
                consultation_fee=500.0
            )
            db.session.add(doctor)
            db.session.commit()
            
            print(f"  ✓ Created doctor profile (ID: {doctor.id})")
            print("\n✓ SUCCESS! Doctor created successfully")
            print("\nTest Doctor Credentials:")
            print("  Username: testdoctor")
            print("  Password: doctor123")
            print("\nYou can now try logging in as this doctor.")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n✗ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    test_add_doctor()