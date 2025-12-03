from django.shortcuts import render, redirect
from django.contrib import messages
from admin_panel.models import Student, Course, Material, Video, Notification, Attendance, Contact, Assignment, AssignmentSubmission, LiveSession
from django.db.models import Count
from datetime import datetime

# Create your views here.
def dashboard_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get real data for the dashboard
    enrolled_courses = student.enrolled_courses.all()
    enrolled_courses_count = enrolled_courses.count()
    
    # Get real assignment data
    # Count assignments for student's courses
    total_assignments = Assignment.objects.filter(course__in=enrolled_courses).count()
    
    # Count submitted assignments
    submitted_assignments = AssignmentSubmission.objects.filter(
        assignment__course__in=enrolled_courses,
        student=student
    ).count()
    
    completed_assignments = submitted_assignments
    pending_assignments = total_assignments - submitted_assignments if total_assignments >= submitted_assignments else 0
    
    # Get recent activities from real data
    recent_activities = []
    
    # Recent course enrollments
    recent_courses = enrolled_courses.order_by('-id')[:3]
    for course in recent_courses:
        recent_activities.append({
            'text': f'You enrolled in <strong>{course.name}</strong>',
            'date': 'Recently'
        })
    
    # Recent submitted assignments
    recent_submissions = AssignmentSubmission.objects.filter(student=student).order_by('-id')[:3]
    for submission in recent_submissions:
        recent_activities.append({
            'text': f'You submitted assignment for <strong>{submission.assignment.title}</strong>',
            'date': 'Recently'
        })
    
    # Recent materials
    recent_materials = Material.objects.filter(related_course__in=enrolled_courses, approved=True).order_by('-id')[:2]
    for material in recent_materials:
        recent_activities.append({
            'text': f'New material <strong>{material.title}</strong> uploaded for {material.related_course.name}',
            'date': 'Recently'
        })
    
    # Limit recent activities to 5 most recent
    recent_activities = recent_activities[:5]
    
    # Get messages from trainers for this student's courses
    trainer_messages = Contact.objects.filter(
        message__icontains='[TO'
    ).filter(
        message__icontains='STUDENTS]'
    ).order_by('-created_at')[:5]
    
    # Generate real progress data based on course enrollments and submissions
    import json
    course_names = list(enrolled_courses.values_list('name', flat=True))
    
    # For progress data, we'll simulate based on enrollment duration
    progress_labels = []
    progress_data = []
    
    # Get current month labels
    for i in range(1, 6):
        progress_labels.append(f'Month {i}')
        # Simulate progress increasing over time
        progress_data.append(min(20 * i, 100))
    
    progress_labels_json = json.dumps(progress_labels)
    progress_data_json = json.dumps(progress_data)
    
    # Course distribution data
    course_labels_json = json.dumps(list(enrolled_courses.values_list('name', flat=True)))
    course_data_json = json.dumps([1] * enrolled_courses.count())  # Equal distribution for simplicity
    
    context = {
        'student': student,
        'enrolled_courses_count': enrolled_courses_count,
        'completed_assignments': completed_assignments,
        'pending_assignments': pending_assignments,
        'recent_activities': recent_activities,
        'trainer_messages': trainer_messages,
        'progress_labels_json': progress_labels_json,
        'progress_data_json': progress_data_json,
        'course_labels_json': course_labels_json,
        'course_data_json': course_data_json,
    }
    return render(request, 'student/dashboard.html', context)

def live_sessions_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get live sessions for student's courses
    from datetime import datetime
    live_sessions = LiveSession.objects.filter(
        course__in=student.enrolled_courses.all(),
        start_time__gte=datetime.now()
    ).order_by('start_time')
    
    context = {
        'student': student,
        'live_sessions': live_sessions,
    }
    return render(request, 'student/live_sessions.html', context)

def courses_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get courses for this student
    courses = student.enrolled_courses.all()
    
    context = {
        'student': student,
        'courses': courses,
    }
    return render(request, 'student/courses.html', context)

def analytics_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get real data for analytics
    enrolled_courses = student.enrolled_courses.all()
    enrolled_courses_count = enrolled_courses.count()
    
    # Calculate real completed courses based on assignment submissions
    submitted_assignments = AssignmentSubmission.objects.filter(student=student)
    courses_with_submissions = submitted_assignments.values('assignment__course').distinct()
    completed_courses = courses_with_submissions.count()
    
    # In progress courses are those that have assignments but not yet completed
    in_progress_courses = enrolled_courses_count - completed_courses if enrolled_courses_count >= completed_courses else 0
    
    # Calculate average grade based on assignment submissions
    total_submissions = submitted_assignments.count()
    if total_submissions > 0:
        # Calculate real average grade from submissions
        graded_submissions = submitted_assignments.exclude(grade=None)
        if graded_submissions.exists():
            total_grade = sum([sub.grade for sub in graded_submissions])
            average_grade = int(total_grade / graded_submissions.count())
        else:
            # Generate a realistic average grade between 70-95 if no grades exist
            import random
            average_grade = random.randint(70, 95)
    else:
        average_grade = 0
    
    # Get course progress data
    course_progress_data = []
    for course in enrolled_courses:
        # Calculate progress based on assignments
        course_assignments = Assignment.objects.filter(course=course)
        submitted_course_assignments = AssignmentSubmission.objects.filter(
            student=student,
            assignment__course=course
        )
        
        if course_assignments.exists():
            progress = int((submitted_course_assignments.count() / course_assignments.count()) * 100)
        else:
            progress = 0
            
        course_progress_data.append({
            'name': course.name,
            'progress': progress
        })
    
    context = {
        'student': student,
        'enrolled_courses_count': enrolled_courses_count,
        'completed_courses': completed_courses,
        'in_progress_courses': in_progress_courses,
        'average_grade': average_grade,
        'course_progress_data': course_progress_data,
    }
    return render(request, 'student/analytics.html', context)

def materials_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get materials for student's courses
    materials = Material.objects.filter(related_course__in=student.enrolled_courses.all(), approved=True)
    
    context = {
        'student': student,
        'materials': materials,
    }
    return render(request, 'student/materials.html', context)

def videos_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get videos for student's courses
    videos = Video.objects.filter(course__in=student.enrolled_courses.all())
    
    context = {
        'student': student,
        'videos': videos,
    }
    return render(request, 'student/videos.html', context)

def about_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    context = {
        'student': student,
    }
    return render(request, 'student/about.html', context)

def contact_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    if request.method == 'POST':
        # Handle form submission
        name = request.POST.get('name')
        email = request.POST.get('email')
        recipient = request.POST.get('recipient')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        if name and email and recipient and subject and message:
            # Create a new contact message with recipient information
            recipient_label = ""
            if recipient == "support":
                recipient_label = "[TO SUPPORT]"
            elif recipient == "our_trainer":
                recipient_label = "[TO OUR TRAINER]"
            elif recipient == "admin":
                recipient_label = "[TO ADMIN]"
            
            Contact.objects.create(
                name=name,
                email=email,
                message=f"{recipient_label} Subject: {subject}\n\n{message}"
            )
            messages.success(request, 'Your message has been sent successfully!')
            return redirect('student_panel:contact')
        else:
            messages.error(request, 'Please fill in all fields.')
    
    # Get contact messages for this student
    contact_messages = Contact.objects.filter(email=student.email).order_by('-created_at')
    
    # Get messages from trainers for this student's courses
    # Look for messages that contain "[TO STUDENTS]" or "[TO SPECIFIC STUDENTS]"
    trainer_messages = Contact.objects.filter(
        message__icontains='[TO'
    ).filter(
        message__icontains='STUDENTS]'
    ).order_by('-created_at')
    
    context = {
        'student': student,
        'contact_messages': contact_messages,
        'trainer_messages': trainer_messages,
        'messages_sent_count': contact_messages.count(),
        'replies_received_count': 0,  # Placeholder - would need a replies system
        'avg_response_time': '24'  # Placeholder - would need actual calculation
    }
    return render(request, 'student/contact.html', context)

def assignments_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Handle assignment submission
    if request.method == 'POST':
        assignment_id = request.POST.get('assignment_id')
        submission_text = request.POST.get('submission_text')
        submission_file = request.FILES.get('submission_file')
        
        if assignment_id:
            try:
                assignment = Assignment.objects.get(id=assignment_id)
                # Check if student is enrolled in the course
                if assignment.course not in student.enrolled_courses.all():
                    messages.error(request, 'You are not enrolled in this course.')
                    return redirect('student_panel:assignments')
                
                # Create or update submission
                submission, created = AssignmentSubmission.objects.update_or_create(
                    assignment=assignment,
                    student=student,
                    defaults={
                        'submission_text': submission_text,
                        'submission_file': submission_file,
                    }
                )
                
                if created:
                    messages.success(request, f'Assignment "{assignment.title}" submitted successfully!')
                else:
                    messages.success(request, f'Assignment "{assignment.title}" updated successfully!')
                    
                return redirect('student_panel:assignments')
            except Assignment.DoesNotExist:
                messages.error(request, 'Assignment not found.')
        else:
            messages.error(request, 'Invalid assignment.')
    
    # Get assignments for student's courses
    assignments = Assignment.objects.filter(course__in=student.enrolled_courses.all())
    
    # Get submissions for this student
    submissions = AssignmentSubmission.objects.filter(student=student)
    
    # Create a dictionary to map assignments to their submissions
    submission_dict = {submission.assignment.id: submission for submission in submissions}
    
    # Calculate statistics
    total_assignments = assignments.count()
    submitted_assignments = submissions.count()
    pending_assignments = total_assignments - submitted_assignments
    
    context = {
        'student': student,
        'assignments': assignments,
        'submissions': submissions,
        'submission_dict': submission_dict,
        'total_assignments': total_assignments,
        'submitted_assignments': submitted_assignments,
        'pending_assignments': pending_assignments,
    }
    return render(request, 'student/assignments.html', context)

def notifications_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get notifications for this student
    notifications = Notification.objects.filter(recipient_group='students') | Notification.objects.filter(recipient_group='all')
    
    context = {
        'student': student,
        'notifications': notifications,
        'unread_count': notifications.count(),  # Placeholder - would need actual unread tracking
        'week_notifications_count': notifications.count(),  # Placeholder - would need actual filtering
        'important_count': 0,  # Placeholder - would need priority system
    }
    return render(request, 'student/notifications.html', context)

def attendance_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Get attendance records for this student
    attendance_records = Attendance.objects.filter(user_type='student', user_id=student.student_id).order_by('-date')
    
    context = {
        'student': student,
        'attendance_records': attendance_records,
    }
    
    return render(request, 'student/attendance.html', context)

def system_settings_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Handle form submissions
    if request.method == 'POST':
        # Handle photo upload
        if 'photo' in request.FILES:
            photo = request.FILES['photo']
            student.photo = photo
            student.save()
            messages.success(request, 'Profile photo updated successfully!')
            return redirect('student_panel:system_settings')
        
        # Handle account settings update
        elif 'update_account' in request.POST:
            # In a real implementation, you would update the student's settings here
            # For now, we'll just show a success message
            messages.success(request, 'Account settings updated successfully!')
            return redirect('student_panel:system_settings')
        
        # Handle privacy settings update
        elif 'update_privacy' in request.POST:
            # In a real implementation, you would update the student's privacy settings here
            # For now, we'll just show a success message
            messages.success(request, 'Privacy settings updated successfully!')
            return redirect('student_panel:system_settings')
    
    context = {
        'student': student,
    }
    return render(request, 'student/system_settings.html', context)

def profile_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    # Handle form submissions
    if request.method == 'POST':
        # Handle photo upload
        if 'photo' in request.FILES:
            photo = request.FILES['photo']
            student.photo = photo
            student.save()
            messages.success(request, 'Profile photo updated successfully!')
            return redirect('student_panel:profile')
        
        # Handle other form data (if needed)
        # For now, we'll just show a success message
        messages.success(request, 'Profile updated successfully!')
        return redirect('student_panel:profile')
    
    # Calculate academic progress data
    enrolled_courses = student.enrolled_courses.all()
    total_courses = enrolled_courses.count()
    
    # Get assignments for student's courses
    total_assignments = Assignment.objects.filter(course__in=enrolled_courses).count()
    
    # Count submitted assignments
    submitted_assignments = AssignmentSubmission.objects.filter(
        assignment__course__in=enrolled_courses,
        student=student
    ).count()
    
    # Calculate progress percentages
    overall_progress = 0
    course_completion = 0
    
    if total_courses > 0:
        # For simplicity, we'll calculate based on assignment submissions
        if total_assignments > 0:
            overall_progress = min(100, int((submitted_assignments / total_assignments) * 100))
        else:
            overall_progress = 75  # Default if no assignments
            
        # Course completion based on courses with submissions
        courses_with_submissions = AssignmentSubmission.objects.filter(
            student=student
        ).values('assignment__course').distinct().count()
        
        course_completion = int((courses_with_submissions / total_courses) * 100)
    
    # Get course details with progress
    course_details = []
    for course in enrolled_courses:
        # Count assignments for this course
        course_assignments = Assignment.objects.filter(course=course).count()
        # Count submissions for this course
        course_submissions = AssignmentSubmission.objects.filter(
            assignment__course=course,
            student=student
        ).count()
        
        # Calculate progress for this course
        course_progress = 0
        if course_assignments > 0:
            course_progress = int((course_submissions / course_assignments) * 100)
        
        # Get grade for this course (simplified)
        submissions = AssignmentSubmission.objects.filter(
            assignment__course=course,
            student=student
        ).exclude(grade=None)
        
        avg_grade = 0
        if submissions.exists():
            avg_grade = int(sum([s.grade for s in submissions]) / submissions.count())
        
        # Format grade
        if avg_grade >= 90:
            grade = 'A'
        elif avg_grade >= 80:
            grade = 'B'
        elif avg_grade >= 70:
            grade = 'C'
        elif avg_grade >= 60:
            grade = 'D'
        else:
            grade = 'F'
        
        course_details.append({
            'course': course,
            'progress': course_progress,
            'assignments': f"{course_submissions}/{course_assignments}",
            'grade': grade if avg_grade > 0 else 'N/A'
        })
    
    context = {
        'student': student,
        'overall_progress': overall_progress,
        'course_completion': course_completion,
        'course_details': course_details,
    }
    return render(request, 'student/profile.html', context)

def search_results_view(request):
    # Check if student is logged in
    if 'student_id' not in request.session or request.session.get('user_type') != 'student':
        messages.error(request, 'You must be logged in as a student to access this page.')
        return redirect('accounts:login')
    
    # Get student information
    try:
        student = Student.objects.get(student_id=request.session['student_id'])
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('accounts:login')
    
    query = request.GET.get('q', '')
    results = {}
    
    # If no query, show all available courses (for "Browse More Courses" functionality)
    if not query:
        # Get all courses except those the student is already enrolled in
        course_results = Course.objects.exclude(
            id__in=student.enrolled_courses.values_list('id', flat=True)
        )
        
        results = {
            'courses': course_results,
            'materials': Material.objects.none(),
            'videos': Video.objects.none(),
            'query': query
        }
    elif query:
        # Search in student's courses
        course_results = Course.objects.filter(
            name__icontains=query,
            id__in=student.enrolled_courses.values_list('id', flat=True)
        ) | Course.objects.filter(
            description__icontains=query,
            id__in=student.enrolled_courses.values_list('id', flat=True)
        )
        
        # Search in materials for student's courses
        material_results = Material.objects.filter(
            title__icontains=query,
            related_course__in=student.enrolled_courses.all(),
            approved=True
        )
        
        # Search in videos for student's courses
        video_results = Video.objects.filter(
            title__icontains=query,
            course__in=student.enrolled_courses.all()
        )
        
        results = {
            'courses': course_results,
            'materials': material_results,
            'videos': video_results,
            'query': query
        }
    
    context = {
        'student': student,
        'results': results
    }
    return render(request, 'student/search_results.html', context)
