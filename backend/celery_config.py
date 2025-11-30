from celery import Celery
from celery.schedules import crontab

def make_celery(app):
    celery = Celery(
        app.import_name,
        backend=app.config['CELERY_RESULT_BACKEND'],
        broker=app.config['CELERY_BROKER_URL']
    )
    celery.conf.update(app.config)
    
    # Configure periodic tasks
    celery.conf.beat_schedule = {
        'send-daily-reminders': {
            'task': 'tasks.send_daily_appointment_reminders',
            'schedule': crontab(hour=8, minute=0),  # Every day at 8 AM
        },
        'send-monthly-reports': {
            'task': 'tasks.send_monthly_doctor_reports',
            'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 1st of every month at 9 AM
        },
    }
    
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    
    celery.Task = ContextTask
    return celery