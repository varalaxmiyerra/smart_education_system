from django.test import TestCase
from django.contrib.auth.models import User
from .models import Trainer, Student, Course, Attendance
from datetime import date

class AttendanceModelTest(TestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Create test trainer
        self.trainer = Trainer.objects.create(
            trainer_id='TRN001',
            name='Test Trainer',
            email='trainer@test.com',
            subject='Mathematics',
            password='trainer123'
        )
        
        # Create test student
        self.student = Student.objects.create(
            student_id='STU001',
            name='Test Student',
            email='student@test.com',
            password='student123'
        )
        
        # Create test course
        self.course = Course.objects.create(
            name='Test Course',
            description='A test course',
            trainer=self.trainer
        )
        
        # Add student to course
        self.student.enrolled_courses.add(self.course)

    def test_attendance_creation(self):
        """Test that attendance records can be created"""
        # Create student attendance
        student_attendance = Attendance.objects.create(
            user_type='student',
            user_id=self.student.student_id,
            user_name=self.student.name,
            date=date.today(),
            status='present',
            course=self.course,
            marked_by=self.user
        )
        
        # Create trainer attendance
        trainer_attendance = Attendance.objects.create(
            user_type='trainer',
            user_id=self.trainer.trainer_id,
            user_name=self.trainer.name,
            date=date.today(),
            status='present',
            marked_by=self.user
        )
        
        # Check that attendance records were created
        self.assertEqual(Attendance.objects.count(), 2)
        self.assertEqual(student_attendance.user_type, 'student')
        self.assertEqual(trainer_attendance.user_type, 'trainer')
        self.assertEqual(student_attendance.status, 'present')
        self.assertEqual(trainer_attendance.status, 'present')

    def test_attendance_str_representation(self):
        """Test the string representation of attendance records"""
        attendance = Attendance.objects.create(
            user_type='student',
            user_id=self.student.student_id,
            user_name=self.student.name,
            date=date.today(),
            status='present',
            course=self.course,
            marked_by=self.user
        )
        
        expected_str = f"{self.student.name} - {date.today()} - present"
        self.assertEqual(str(attendance), expected_str)