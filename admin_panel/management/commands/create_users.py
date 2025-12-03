from django.core.management.base import BaseCommand
from admin_panel.models import Trainer, Student

class Command(BaseCommand):
    help = 'Create sample trainer and student users'

    def handle(self, *args, **options):
        # Create a trainer
        trainer, created = Trainer.objects.get_or_create(
            trainer_id='TRN001',
            defaults={
                'name': 'John Trainer',
                'email': 'john@example.com',
                'subject': 'Mathematics',
                'experience': '10 years teaching',
                'password': 'trainer123'
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('Successfully created trainer "John Trainer"')
            )
        else:
            self.stdout.write(
                self.style.WARNING('Trainer "John Trainer" already exists')
            )

        # Create a student
        student, created = Student.objects.get_or_create(
            student_id='STD001',
            defaults={
                'name': 'Jane Student',
                'email': 'jane@example.com',
                'password': 'student123'
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('Successfully created student "Jane Student"')
            )
        else:
            self.stdout.write(
                self.style.WARNING('Student "Jane Student" already exists')
            )