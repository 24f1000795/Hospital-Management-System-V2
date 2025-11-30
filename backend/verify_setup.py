#!/usr/bin/env python
"""
Setup Verification Script for Hospital Management System
Run this script to verify all components are properly installed
"""

import sys
import subprocess
import os

def check_python_version():
    """Check if Python version is 3.9+"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} installed")
        return True
    else:
        print(f"✗ Python version {version.major}.{version.minor} is too old. Need 3.9+")
        return False

def check_package(package_name, import_name=None):
    """Check if a Python package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✓ {package_name} installed")
        return True
    except ImportError:
        print(f"✗ {package_name} NOT installed")
        return False

def check_redis():
    """Check if Redis is running"""
    print("\nChecking Redis...")
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, decode_responses=True)
        r.ping()
        print("✓ Redis is running and accessible")
        return True
    except Exception as e:
        print(f"✗ Redis connection failed: {str(e)}")
        print("  Make sure Redis server is running: redis-server")
        return False

def check_database():
    """Check if database can be created"""
    print("\nChecking Database...")
    try:
        from models import db
        from app import create_app
        
        app = create_app()
        with app.app_context():
            db.create_all()
        print("✓ Database can be created successfully")
        return True
    except Exception as e:
        print(f"✗ Database error: {str(e)}")
        return False

def check_celery():
    """Check if Celery is properly configured"""
    print("\nChecking Celery...")
    try:
        from celery import Celery
        print("✓ Celery installed")
        return True
    except Exception as e:
        print(f"✗ Celery error: {str(e)}")
        return False

def check_node():
    """Check if Node.js and npm are installed"""
    print("\nChecking Node.js and npm...")
    try:
        node_version = subprocess.check_output(['node', '--version'], stderr=subprocess.STDOUT)
        print(f"✓ Node.js {node_version.decode().strip()} installed")
        
        npm_version = subprocess.check_output(['npm.cmd', '--version'], stderr=subprocess.STDOUT)
        print(f"✓ npm {npm_version.decode().strip()} installed")
        return True
    except Exception as e:
        print(f"✗ Node.js or npm not found: {str(e)}")
        return False

def check_file_structure():
    """Check if key files exist"""
    print("\nChecking project structure...")
    required_files = [
        'app.py',
        'config.py',
        'models.py',
        'tasks.py',
        'celery_config.py',
        'celery_worker.py',
        'cache.py',
        'requirements.txt',
        'routes/auth.py',
        'routes/admin.py',
        'routes/doctor.py',
        'routes/patient.py',
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"✗ {file} NOT FOUND")
            all_exist = False
    
    return all_exist

def main():
    print("=" * 60)
    print("Hospital Management System - Setup Verification")
    print("=" * 60)
    
    results = []
    
    # Check Python version
    results.append(("Python Version", check_python_version()))
    
    # Check required Python packages
    print("\nChecking required Python packages...")
    packages = [
        ('Flask', 'flask'),
        ('Flask-SQLAlchemy', 'flask_sqlalchemy'),
        ('Flask-CORS', 'flask_cors'),
        ('Flask-JWT-Extended', 'flask_jwt_extended'),
        ('Flask-Mail', 'flask_mail'),
        ('Celery', 'celery'),
        ('Redis', 'redis'),
    ]
    
    for pkg_name, import_name in packages:
        results.append((pkg_name, check_package(pkg_name, import_name)))
    
    # Check Redis connection
    results.append(("Redis Connection", check_redis()))
    
    # Check database
    results.append(("Database Setup", check_database()))
    
    # Check Celery
    results.append(("Celery", check_celery()))
    
    # Check Node.js
    results.append(("Node.js/npm", check_node()))
    
    # Check file structure
    results.append(("File Structure", check_file_structure()))
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name:.<40} {status}")
    
    print(f"\nTotal: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n✓ All checks passed! Your setup is complete.")
        print("\nNext steps:")
        print("1. Start Redis: redis-server")
        print("2. Run backend: python app.py")
        print("3. Run Celery worker: celery -A celery_worker.celery worker --loglevel=info --pool=solo")
        print("4. Run Celery beat: celery -A celery_worker.celery beat --loglevel=info")
        print("5. Run frontend: cd ../frontend && npm run dev")
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("- Install missing packages: pip install -r requirements.txt")
        print("- Start Redis: redis-server")
        print("- Check if all files are in the correct location")
    
    print("\n" + "=" * 60)

if __name__ == '__main__':
    main()