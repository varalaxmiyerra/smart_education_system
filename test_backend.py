import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_education_system.settings')
django.setup()

# Test database connection and model operations
from admin_panel.models import Trainer, Student, Course

print("Testing database connection and model operations...")

# Test 1: Count existing records
print(f"Existing trainers: {Trainer.objects.count()}")
print(f"Existing students: {Student.objects.count()}")
print(f"Existing courses: {Course.objects.count()}")

# Test 2: Try to create a test trainer
try:
    trainer = Trainer.objects.create(
        trainer_id='TEST001',
        name='Test Trainer',
        email='test@example.com',
        subject='Test Subject',
        experience='Test experience',
        password='test123'
    )
    print(f"Created test trainer: {trainer.name}")
    
    # Test 3: Try to update the trainer
    trainer.name = 'Updated Test Trainer'
    trainer.save()
    print(f"Updated trainer name to: {trainer.name}")
    
    # Test 4: Try to delete the trainer
    trainer_id = trainer.id
    trainer.delete()
    print(f"Deleted trainer with ID: {trainer_id}")
    
except Exception as e:
    print(f"Error during testing: {e}")

print("Database test completed.")