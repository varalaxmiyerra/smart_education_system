import os
import sys
import django
from django.utils import timezone
from datetime import datetime, timedelta

# Add the project directory to the Python path
sys.path.append('c:\\Users\\LENOVO\\Desktop\\smart educaationsystem')

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_education_system.settings')

# Setup Django
django.setup()

from admin_panel.models import Trainer, Course, LiveSession

def add_sample_live_sessions():
    # Get the default trainer
    try:
        trainer = Trainer.objects.get(trainer_id='TRN001')
    except Trainer.DoesNotExist:
        print("Default trainer not found. Please create a trainer first.")
        return
    
    # Get some courses for this trainer
    courses = list(Course.objects.filter(trainer=trainer)[:4])
    if not courses:
        print("No courses found for this trainer. Please create courses first.")
        return
    
    print(f"Found {len(courses)} courses for trainer {trainer.name}")
    
    # Create sample live sessions
    sample_sessions = []
    
    # Create sessions based on available courses
    for i, course in enumerate(courses):
        days_ahead = i + 1
        hour = 10 + i * 2  # Different hours for each session
        
        session_data = {
            'title': f'{course.name} Live Session',
            'course': course,
            'trainer': trainer,
            'start_time': timezone.now() + timedelta(days=days_ahead, hours=hour),
            'end_time': timezone.now() + timedelta(days=days_ahead, hours=hour, minutes=90),
            'meeting_link': f'https://zoom.us/j/{1234567890 + i}',
            'room': f'Virtual Classroom {chr(65 + i)}',  # A, B, C, D
            'description': f'Interactive session for {course.name}'
        }
        sample_sessions.append(session_data)
    
    # Create the live sessions
    for session_data in sample_sessions:
        session, created = LiveSession.objects.get_or_create(
            title=session_data['title'],
            course=session_data['course'],
            trainer=session_data['trainer'],
            start_time=session_data['start_time'],
            end_time=session_data['end_time'],
            defaults={
                'meeting_link': session_data['meeting_link'],
                'room': session_data['room'],
                'description': session_data['description']
            }
        )
        
        if created:
            print(f"Created live session: {session.title}")
        else:
            print(f"Live session already exists: {session.title}")

if __name__ == '__main__':
    add_sample_live_sessions()