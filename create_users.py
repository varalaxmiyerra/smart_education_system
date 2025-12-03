from admin_panel.models import Trainer, Student

# Create a trainer
trainer = Trainer.objects.create(
    trainer_id='TRN001',
    name='John Trainer',
    email='john@example.com',
    subject='Mathematics',
    experience='10 years teaching',
    password='trainer123'
)

# Create a student
student = Student.objects.create(
    student_id='STD001',
    name='Jane Student',
    email='jane@example.com',
    password='student123'
)

print("Trainer and student created successfully!")