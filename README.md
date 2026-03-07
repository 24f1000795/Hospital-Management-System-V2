# Hospital Management System

A comprehensive web-based Hospital Management System built with Flask and Vue.js.

## Features

### Three User Roles
- **Admin**: Manage doctors, patients, and appointments
- **Doctor**: View appointments, manage patient records, set availability
- **Patient**: Book appointments, view medical history, manage profile

### Key Functionalities
- 🔐 JWT-based authentication
- 📅 Appointment booking and management
- 👨‍⚕️ Doctor availability scheduling
- 📊 Dashboard with statistics
- 🔍 Search functionality for doctors and patients
- 📝 Treatment records and medical history
- 📥 Export treatment history as CSV
- ⚡ Redis caching for performance
- 🔄 Background jobs with Celery
  - Daily appointment reminders
  - Monthly doctor reports
  - Async CSV exports

## Tech Stack

### Backend
- Flask 3.0.0
- SQLAlchemy (SQLite)
- Flask-JWT-Extended
- Redis
- Celery
- Flask-Mail

### Frontend
- Vue.js 3
- Vue Router
- Pinia (State Management)
- Bootstrap 5
- Axios

## Prerequisites

- Python 3.9+
- Node.js 16+
- Redis
- npm or yarn

## Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd hospital-management-system
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

The backend will start on `http://localhost:5000`

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

### 3. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will start on `http://localhost:5173`

### 4. Redis Setup

Make sure Redis is running:

```bash
redis-server
```

### 5. Celery Setup (Optional - for background jobs)

**Terminal 1 - Celery Worker:**
```bash
cd backend
venv\Scripts\activate
celery -A celery_worker.celery worker --loglevel=info --pool=solo
```

**Terminal 2 - Celery Beat (Scheduler):**
```bash
cd backend
venv\Scripts\activate
celery -A celery_worker.celery beat --loglevel=info
```

## Quick Start (Windows)

Run the automated start script:

```bash
cd backend
start_all.bat
```

This will start all services (Redis, Flask, Celery, Frontend) in separate windows.

## Project Structure

```
hospital-management-system/
├── backend/
│   ├── app.py                 # Flask application
│   ├── config.py              # Configuration
│   ├── models.py              # Database models
│   ├── cache.py               # Redis caching
│   ├── tasks.py               # Celery tasks
│   ├── celery_config.py       # Celery configuration
│   ├── celery_worker.py       # Celery worker
│   ├── requirements.txt       # Python dependencies
│   └── routes/
│       ├── auth.py            # Authentication routes
│       ├── admin.py           # Admin routes
│       ├── doctor.py          # Doctor routes
│       └── patient.py         # Patient routes
│
└── frontend/
    ├── src/
    │   ├── App.vue           # Root component
    │   ├── main.js           # Entry point
    │   ├── components/       # Reusable components
    │   ├── views/            # Page components
    │   ├── router/           # Vue Router
    │   ├── stores/           # Pinia stores
    │   └── services/         # API services
    ├── package.json
    ├── vite.config.js
    └── index.html
```

## Database Schema

### Tables
- **users** - All users (admin, doctors, patients)
- **doctors** - Doctor profiles
- **patients** - Patient profiles
- **departments** - Medical departments
- **appointments** - Appointment records
- **treatments** - Treatment records
- **doctor_availability** - Doctor schedules

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login
- `POST /api/auth/register` - Register patient
- `GET /api/auth/profile` - Get profile

### Admin
- `GET /api/admin/dashboard` - Dashboard stats
- `GET /api/admin/doctors` - List doctors
- `POST /api/admin/doctors` - Create doctor
- `GET /api/admin/patients` - List patients
- `GET /api/admin/appointments` - List appointments

### Doctor
- `GET /api/doctor/dashboard` - Dashboard
- `GET /api/doctor/appointments` - List appointments
- `POST /api/doctor/appointments/:id/complete` - Complete appointment
- `GET /api/doctor/patients` - List patients
- `POST /api/doctor/availability` - Set availability

### Patient
- `GET /api/patient/dashboard` - Dashboard
- `GET /api/patient/doctors` - Search doctors
- `POST /api/patient/appointments` - Book appointment
- `GET /api/patient/appointments` - List appointments
- `GET /api/patient/treatment-history` - Get history
- `GET /api/patient/export-treatments` - Export CSV

## Usage

### As Admin
1. Login with default credentials
2. Add doctors from Admin Dashboard
3. Manage appointments and users
4. View system statistics

### As Doctor
1. Login with credentials provided by admin
2. View scheduled appointments
3. Complete appointments with diagnosis
4. Set weekly availability
5. View patient history

### As Patient
1. Register a new account
2. Search for doctors by specialization
3. Book appointments based on availability
4. View appointment history
5. Access medical records
6. Export treatment history

## Testing

Run the setup verification:

```bash
cd backend
python verify_setup.py
```

## Troubleshooting

See `COMPLETE_SETUP_GUIDE.md` and `QUICK_REFERENCE.md` for detailed troubleshooting steps.

### Common Issues

**Redis Connection Error:**
```bash
redis-server
```

**Port Already in Use:**
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**Module Not Found:**
```bash
pip install -r requirements.txt
```

## Development

### Backend Development
```bash
cd backend
venv\Scripts\activate
python app.py
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Build for Production
```bash
cd frontend
npm run build
```

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is for educational purposes.

## Author

Kalpana Pal - 24f1000795@ds.study.iitm.ac.in

## Acknowledgments

- Flask Documentation
- Vue.js Documentation
- Bootstrap Documentation
- Celery Documentation
