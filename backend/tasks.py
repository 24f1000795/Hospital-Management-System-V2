from celery import shared_task
from datetime import date, datetime, timedelta
from models import db, Appointment, Doctor, Patient, Treatment
import csv
import io
from flask import current_app
import requests

@shared_task(name='tasks.send_daily_appointment_reminders')
def send_daily_appointment_reminders():
    """Send daily reminders to patients with appointments today"""
    print("Running daily appointment reminders task...")
    
    today = date.today()
    appointments = Appointment.query.filter(
        Appointment.appointment_date == today,
        Appointment.status == 'Booked'
    ).all()
    
    for apt in appointments:
        patient = Patient.query.get(apt.patient_id)
        doctor = Doctor.query.get(apt.doctor_id)
        
        message = f"""
        Appointment Reminder
        
        Dear {patient.full_name},
        
        This is a reminder that you have an appointment scheduled today:
        
        Doctor: {doctor.full_name}
        Specialization: {doctor.specialization}
        Time: {apt.appointment_time}
        
        Please arrive 10 minutes early.
        
        Thank you,
        Hospital Management System
        """
        
        # Send via Google Chat Webhook (you need to configure webhook URL)
        send_google_chat_notification(message, patient.full_name)
        
        # Or send via email (if configured)
        # send_email(patient.user.email, 'Appointment Reminder', message)
        
        print(f"Reminder sent to {patient.full_name} for appointment at {apt.appointment_time}")
    
    return f"Sent {len(appointments)} reminders"


@shared_task(name='tasks.send_monthly_doctor_reports')
def send_monthly_doctor_reports():
    """Send monthly activity report to doctors"""
    print("Running monthly doctor reports task...")
    
    # Get last month's date range
    today = date.today()
    first_day_this_month = today.replace(day=1)
    last_day_last_month = first_day_this_month - timedelta(days=1)
    first_day_last_month = last_day_last_month.replace(day=1)
    
    doctors = Doctor.query.all()
    
    for doctor in doctors:
        # Get appointments for last month
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date >= first_day_last_month,
            Appointment.appointment_date <= last_day_last_month
        ).all()
        
        # Generate HTML report
        html_content = generate_doctor_report_html(doctor, appointments, first_day_last_month, last_day_last_month)
        
        # Send via email
        subject = f"Monthly Activity Report - {last_day_last_month.strftime('%B %Y')}"
        send_email(doctor.user.email, subject, html_content)
        
        print(f"Report sent to Dr. {doctor.full_name}")
    
    return f"Sent reports to {len(doctors)} doctors"


@shared_task(name='tasks.export_patient_treatments_csv')
def export_patient_treatments_csv(patient_id):
    """Export patient treatment history as CSV (User-triggered async job)"""
    print(f"Exporting treatments for patient {patient_id}...")
    
    patient = Patient.query.get(patient_id)
    if not patient:
        return "Patient not found"
    
    appointments = Appointment.query.filter(
        Appointment.patient_id == patient_id,
        Appointment.status == 'Completed'
    ).order_by(Appointment.appointment_date.desc()).all()
    
    # Create CSV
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
    
    csv_data = output.getvalue()
    
    # In a real application, you would:
    # 1. Save the CSV to a file storage (S3, local disk, etc.)
    # 2. Send an email with the CSV attached or a download link
    # 3. Send a notification to the user
    
    # For now, we'll just save it locally
    filename = f"treatment_history_{patient_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = f"exports/{filename}"
    
    # Create exports directory if it doesn't exist
    import os
    os.makedirs('exports', exist_ok=True)
    
    with open(filepath, 'w', newline='') as f:
        f.write(csv_data)
    
    # Send notification to patient
    message = f"Your treatment history has been exported successfully. File: {filename}"
    # send_notification(patient.user.email, message)
    
    print(f"CSV exported for patient {patient.full_name}: {filepath}")
    
    return f"CSV exported: {filepath}"


def generate_doctor_report_html(doctor, appointments, start_date, end_date):
    """Generate HTML report for doctor's monthly activity"""
    
    total_appointments = len(appointments)
    completed = len([a for a in appointments if a.status == 'Completed'])
    cancelled = len([a for a in appointments if a.status == 'Cancelled'])
    
    # Create appointments table
    appointments_rows = ""
    for apt in appointments[:20]:  # Show latest 20
        appointments_rows += f"""
        <tr>
            <td>{apt.appointment_date}</td>
            <td>{apt.patient.full_name}</td>
            <td>{apt.status}</td>
            <td>{apt.treatment.diagnosis if apt.treatment else 'N/A'}</td>
        </tr>
        """
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #0d6efd; }}
            table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #0d6efd; color: white; }}
            .stats {{ display: flex; gap: 20px; margin: 20px 0; }}
            .stat-card {{ background: #f8f9fa; padding: 20px; border-radius: 8px; flex: 1; }}
            .stat-card h3 {{ margin: 0 0 10px 0; color: #666; }}
            .stat-card p {{ font-size: 2em; margin: 0; color: #0d6efd; }}
        </style>
    </head>
    <body>
        <h1>Monthly Activity Report</h1>
        <p><strong>Doctor:</strong> {doctor.full_name}</p>
        <p><strong>Specialization:</strong> {doctor.specialization}</p>
        <p><strong>Period:</strong> {start_date.strftime('%B %d, %Y')} - {end_date.strftime('%B %d, %Y')}</p>
        
        <div class="stats">
            <div class="stat-card">
                <h3>Total Appointments</h3>
                <p>{total_appointments}</p>
            </div>
            <div class="stat-card">
                <h3>Completed</h3>
                <p>{completed}</p>
            </div>
            <div class="stat-card">
                <h3>Cancelled</h3>
                <p>{cancelled}</p>
            </div>
        </div>
        
        <h2>Recent Appointments</h2>
        <table>
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Patient</th>
                    <th>Status</th>
                    <th>Diagnosis</th>
                </tr>
            </thead>
            <tbody>
                {appointments_rows}
            </tbody>
        </table>
        
        <p style="margin-top: 30px; color: #666;">
            This is an automated report generated by Hospital Management System.
        </p>
    </body>
    </html>
    """
    
    return html


def send_google_chat_notification(message, recipient_name):
    """Send notification via Google Chat Webhook"""
    # You need to create a Google Chat webhook and add the URL here
    webhook_url = "YOUR_GOOGLE_CHAT_WEBHOOK_URL"  # Replace with actual webhook URL
    
    if webhook_url == "YOUR_GOOGLE_CHAT_WEBHOOK_URL":
        print(f"Google Chat webhook not configured. Message for {recipient_name}:")
        print(message)
        return
    
    payload = {
        "text": f"*Message for {recipient_name}*\n{message}"
    }
    
    try:
        response = requests.post(webhook_url, json=payload)
        if response.status_code == 200:
            print(f"Notification sent to {recipient_name} via Google Chat")
        else:
            print(f"Failed to send notification: {response.status_code}")
    except Exception as e:
        print(f"Error sending notification: {str(e)}")


def send_email(to_email, subject, html_content):
    """Send email using Flask-Mail"""
    try:
        from flask_mail import Mail, Message
        
        mail = Mail(current_app)
        
        msg = Message(
            subject=subject,
            sender=current_app.config.get('MAIL_USERNAME', 'noreply@hospital.com'),
            recipients=[to_email],
            html=html_content
        )
        
        mail.send(msg)
        print(f"Email sent to {to_email}")
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        print(f"Email would have been sent to: {to_email}")
        print(f"Subject: {subject}")