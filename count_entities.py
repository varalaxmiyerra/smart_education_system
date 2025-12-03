import os
import sys
import django
from django.conf import settings

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_education_system.settings')
django.setup()

from admin_panel.models import Student, Trainer, Course, Material

def count_entities():
    student_count = Student.objects.count()
    trainer_count = Trainer.objects.count()
    course_count = Course.objects.count()
    material_count = Material.objects.count()
    
    print(f"Students: {student_count}")
    print(f"Trainers: {trainer_count}")
    print(f"Courses: {course_count}")
    print(f"Materials: {material_count}")

if __name__ == "__main__":
    count_entities()