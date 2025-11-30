#!/usr/bin/env python
"""
Initialize departments in the database
Run this if departments are not showing up
"""

from app import create_app
from models import db, Department

def init_departments():
    app = create_app()
    
    with app.app_context():
        # Check if departments exist
        existing = Department.query.count()
        if existing > 0:
            print(f"✓ {existing} departments already exist in database")
            departments = Department.query.all()
            for dept in departments:
                print(f"  - {dept.name}")
            return
        
        # Create default departments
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
        
        print("Creating departments...")
        for dept_data in departments_data:
            dept = Department(**dept_data)
            db.session.add(dept)
            print(f"  ✓ Created: {dept_data['name']}")
        
        db.session.commit()
        print(f"\n✓ Successfully created {len(departments_data)} departments!")

if __name__ == '__main__':
    init_departments()