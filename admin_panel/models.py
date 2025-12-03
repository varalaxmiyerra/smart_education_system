from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Create your models here.
class Trainer(models.Model):
    trainer_id = models.CharField(max_length=20, unique=True, default='TRN001')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=100)
    experience = models.TextField()
    password = models.CharField(max_length=100, default='password123')
    photo = models.ImageField(upload_to='trainer_photos/', blank=True, null=True)
    
    def __str__(self):
        return str(self.name)

class Student(models.Model):
    student_id = models.CharField(max_length=20, unique=True, default='STD001')
    name = models.CharField(max_length=100)
    email = models.EmailField()
    enrolled_courses = models.ManyToManyField('Course', blank=True)
    password = models.CharField(max_length=100, default='password123')
    photo = models.ImageField(upload_to='student_photos/', blank=True, null=True)
    
    def __str__(self):
        return str(self.name)

class Course(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE)
    image_url = models.URLField(blank=True, null=True)
    
    def __str__(self):
        return str(self.name)

class Material(models.Model):
    title = models.CharField(max_length=100)
    file = models.FileField(upload_to='materials/')
    related_course = models.ForeignKey(Course, on_delete=models.CASCADE)
    upload_date = models.DateTimeField(default=timezone.now)
    approved = models.BooleanField(default=False)
    image = models.ImageField(upload_to='material_images/', blank=True, null=True)  # Added image field
    
    def __str__(self):
        return str(self.title)

class Video(models.Model):
    title = models.CharField(max_length=100)
    video_link = models.URLField(blank=True, null=True)
    video_file = models.FileField(upload_to='videos/', blank=True, null=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    # Add thumbnail field for video thumbnails
    thumbnail = models.ImageField(upload_to='video_thumbnails/', blank=True, null=True)
    
    def __str__(self):
        return str(self.title)
        
    def get_video_url(self):
        """Return the appropriate video URL based on whether it's a link or uploaded file"""
        if self.video_link:
            return self.video_link
        elif self.video_file:
            return self.video_file.url if self.video_file else None
        return None
        
    def is_uploaded(self):
        """Check if this is an uploaded video"""
        return bool(self.video_file)

class Notification(models.Model):
    message = models.TextField()
    recipient_group = models.CharField(max_length=20, choices=[
        ('trainers', 'Trainers'),
        ('students', 'Students'),
        ('all', 'All Users'),
    ])
    date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return str(self.message[:50])

class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    replied = models.BooleanField(default=False)  # Add replied field
    
    def __str__(self):
        return f"Message from {self.name}"

class Attendance(models.Model):
    ATTENDANCE_STATUS = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
    ]
    
    user_type = models.CharField(max_length=10, choices=[('student', 'Student'), ('trainer', 'Trainer')])
    user_id = models.CharField(max_length=20)  # Either student_id or trainer_id
    user_name = models.CharField(max_length=100)
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=ATTENDANCE_STATUS, default='present')
    course = models.ForeignKey('Course', on_delete=models.CASCADE, null=True, blank=True)
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user_name} - {self.date} - {self.status}"
    
    class Meta:
        unique_together = ('user_id', 'date', 'course')
        ordering = ['-date']

class LiveSession(models.Model):
    title = models.CharField(max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    meeting_link = models.URLField(blank=True, null=True)
    room = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.title} - {self.start_time.strftime('%Y-%m-%d %H:%M')}"
    
    class Meta:
        ordering = ['start_time']

class Assignment(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE)
    due_date = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)
    file = models.FileField(upload_to='assignments/', blank=True, null=True)
    
    def __str__(self):
        return f"{self.title} - {self.course.name}"
    
    class Meta:
        ordering = ['-created_at']

class AssignmentSubmission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    submission_file = models.FileField(upload_to='submissions/', blank=True, null=True)
    submission_text = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(default=timezone.now)
    grade = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    feedback = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.assignment.title} - {self.student.name}"
    
    class Meta:
        unique_together = ('assignment', 'student')
        ordering = ['-submitted_at']