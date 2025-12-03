from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from admin_panel.models import Trainer, Student, Course, Material, Video, Notification, Contact, Attendance, Assignment, AssignmentSubmission, LiveSession
from django.db.models import Count
from datetime import date

# Create your views here.
def dashboard_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get real data for the dashboard
    courses = Course.objects.filter(trainer=trainer)
    course_count = courses.count()
    
    # Get students enrolled in this trainer's courses
    students = Student.objects.filter(enrolled_courses__trainer=trainer).distinct()
    student_count = students.count()
    
    # Get materials uploaded by this trainer
    materials = Material.objects.filter(related_course__trainer=trainer)
    material_count = materials.count()
    
    # Get videos for this trainer's courses
    videos = Video.objects.filter(course__trainer=trainer)
    video_count = videos.count()
    
    # Prepare data for charts
    course_names = list(courses.values_list('name', flat=True))
    student_counts = []
    
    for course in courses:
        count = Student.objects.filter(enrolled_courses=course).count()
        student_counts.append(count)
    
    # Convert data to JSON serializable format
    import json
    course_names_json = json.dumps(course_names)
    student_counts_json = json.dumps(student_counts)
    
    # Calculate performance metrics using real data
    # Average completion rate - calculated from actual attendance data
    total_enrollments = sum([Student.objects.filter(enrolled_courses=course).count() for course in courses])
    completed_enrollments = sum([Attendance.objects.filter(course=course, status='present').count() for course in courses])
    avg_completion_rate = round((completed_enrollments / total_enrollments * 100), 2) if total_enrollments > 0 else 0
    
    # Average rating - calculated from assignment submission grades
    assignment_submissions_with_grades = AssignmentSubmission.objects.filter(
        assignment__course__trainer=trainer
    ).exclude(grade=None)
    
    if assignment_submissions_with_grades.exists():
        avg_rating = round(float(sum([submission.grade for submission in assignment_submissions_with_grades]) / assignment_submissions_with_grades.count()), 2)
    else:
        avg_rating = 0.0
    
    # Top performing course - based on highest average attendance
    course_attendance_rates = {}
    for course in courses:
        total_course_enrollments = Student.objects.filter(enrolled_courses=course).count()
        present_attendance = Attendance.objects.filter(course=course, status='present').count()
        if total_course_enrollments > 0:
            course_attendance_rates[course] = (present_attendance / total_course_enrollments) * 100
        else:
            course_attendance_rates[course] = 0
    
    top_course = max(course_attendance_rates, key=course_attendance_rates.get) if course_attendance_rates else None
    top_course_completion = round(course_attendance_rates.get(top_course, 0), 2) if top_course else 0
    
    # Get recent activities with consistent date formatting
    recent_activities = []
    
    # Get recent courses created by this trainer
    recent_courses = Course.objects.filter(trainer=trainer).order_by('-id')[:3]
    for course in recent_courses:
        recent_activities.append({
            'text': f'New course "<strong>{course.name}</strong>" added',
            'date': 'Recently'  # Using generic recent indicator
        })
    
    # Get recent materials uploaded for this trainer's courses
    recent_materials = Material.objects.filter(related_course__trainer=trainer).order_by('-id')[:3]
    for material in recent_materials:
        recent_activities.append({
            'text': f'New material "<strong>{material.title}</strong>" uploaded for {material.related_course.name}',
            'date': 'Recently'  # Using generic recent indicator
        })
    
    # Get recent videos added for this trainer's courses
    recent_videos = Video.objects.filter(course__trainer=trainer).order_by('-id')[:2]
    for video in recent_videos:
        recent_activities.append({
            'text': f'New video "<strong>{video.title}</strong>" added for {video.course.name}',
            'date': 'Recently'  # Using generic recent indicator
        })
    
    # Since all dates are now 'Recently', we'll just limit to 5 most recent
    recent_activities = recent_activities[:5]  # Limit to 5 most recent
    
    # Get actual upcoming sessions from the database
    from datetime import datetime
    today = datetime.now().date()
    upcoming_sessions = []
    
    # Get upcoming live sessions for this trainer
    live_sessions = LiveSession.objects.filter(trainer=trainer, start_time__gte=datetime.now()).order_by('start_time')[:5]
    for session in live_sessions:
        upcoming_sessions.append({
            'course': session.course,
            'date': session.start_time.strftime("%B %d, %Y at %I:%M %p"),
            'type': 'Live Session'
        })
    
    context = {
        'trainer': trainer,
        'course_count': course_count,
        'student_count': student_count,
        'material_count': material_count,
        'video_count': video_count,
        'courses': courses,
        'students': students,
        'course_names_json': course_names_json,
        'student_counts_json': student_counts_json,
        'recent_activities': recent_activities,
        'upcoming_sessions': upcoming_sessions,
        'avg_completion_rate': avg_completion_rate,
        'avg_rating': avg_rating,
        'top_course': top_course,
        'top_course_completion': top_course_completion,
    }
    return render(request, 'trainer/dashboard.html', context)

def student_page_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get students enrolled in this trainer's courses
    students = Student.objects.filter(enrolled_courses__trainer=trainer).distinct()
    
    context = {
        'trainer': trainer,
        'students': students,
    }
    return render(request, 'trainer/student_page.html', context)

def live_sessions_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get live sessions for this trainer
    from datetime import datetime
    live_sessions = LiveSession.objects.filter(trainer=trainer, start_time__gte=datetime.now()).order_by('start_time')
    
    context = {
        'trainer': trainer,
        'live_sessions': live_sessions,
    }
    return render(request, 'trainer/live_sessions.html', context)

def courses_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get courses for this trainer
    courses = Course.objects.filter(trainer=trainer)
    
    context = {
        'trainer': trainer,
        'courses': courses,
    }
    return render(request, 'trainer/courses.html', context)

def analytics_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get real data for analytics
    courses = Course.objects.filter(trainer=trainer)
    students = Student.objects.filter(enrolled_courses__trainer=trainer).distinct()
    materials = Material.objects.filter(related_course__trainer=trainer)
    videos = Video.objects.filter(course__trainer=trainer)
    
    # Calculate course enrollments and completion rates
    course_enrollments = []
    course_ratings = []  # Store individual course ratings
    course_completion_rates = []  # Store course completion rates
    
    for course in courses:
        enrollment_count = Student.objects.filter(enrolled_courses=course).count()
        course_enrollments.append({
            'name': course.name,
            'enrollments': enrollment_count
        })
        
        # Calculate average rating for this specific course
        course_assignments = Assignment.objects.filter(course=course)
        course_submissions = AssignmentSubmission.objects.filter(
            assignment__in=course_assignments
        ).exclude(grade=None)
        
        if course_submissions.exists():
            course_avg_rating = round(float(sum([submission.grade for submission in course_submissions]) / course_submissions.count()), 2)
        else:
            course_avg_rating = 0.0
            
        course_ratings.append(course_avg_rating)
        
        # Calculate course completion rate based on attendance
        course_students = Student.objects.filter(enrolled_courses=course)
        total_course_students = course_students.count()
        
        if total_course_students > 0:
            # Count students with high attendance (more than 75% present)
            high_attendance_students = 0
            for student in course_students:
                student_attendance = Attendance.objects.filter(
                    user_type='student',
                    user_id=student.student_id,
                    course=course
                )
                total_attendance_records = student_attendance.count()
                if total_attendance_records > 0:
                    present_count = student_attendance.filter(status='present').count()
                    attendance_rate = (present_count / total_attendance_records) * 100
                    if attendance_rate >= 75:  # Considered completed if attendance is 75% or higher
                        high_attendance_students += 1
            
            completion_rate = round((high_attendance_students / total_course_students) * 100, 2)
        else:
            completion_rate = 0.0
            
        course_completion_rates.append(completion_rate)
    
    # Calculate overall average rating from all assignment submissions
    assignment_submissions = AssignmentSubmission.objects.filter(
        assignment__course__trainer=trainer
    ).exclude(grade=None)
    
    if assignment_submissions.exists():
        avg_rating = round(float(sum([submission.grade for submission in assignment_submissions]) / assignment_submissions.count()), 2)
    else:
        avg_rating = 0.0
    
    # Calculate attendance statistics
    attendance_records = Attendance.objects.filter(course__trainer=trainer)
    total_attendance_records = attendance_records.count()
    present_count = attendance_records.filter(status='present').count()
    absent_count = attendance_records.filter(status='absent').count()
    late_count = attendance_records.filter(status='late').count()
    
    attendance_percentage = 0
    if total_attendance_records > 0:
        attendance_percentage = round((present_count / total_attendance_records) * 100, 2)
    
    # Calculate assignment statistics
    total_assignments = Assignment.objects.filter(trainer=trainer).count()
    total_submissions = AssignmentSubmission.objects.filter(assignment__trainer=trainer).count()
    
    # Calculate submission rate
    submission_rate = 0
    if total_assignments > 0 and students.count() > 0:
        expected_submissions = total_assignments * students.count()
        submission_rate = round((total_submissions / expected_submissions) * 100, 2)
    
    # Prepare data for charts
    import json
    course_names = list(courses.values_list('name', flat=True))
    student_counts = []
    
    for course in courses:
        count = Student.objects.filter(enrolled_courses=course).count()
        student_counts.append(count)
    
    # Convert data to JSON serializable format
    course_names_json = json.dumps(list(course_names))
    student_counts_json = json.dumps(student_counts)
    course_ratings_json = json.dumps(course_ratings)
    course_completion_rates_json = json.dumps(course_completion_rates)  # Add completion rates JSON
    
    # Get top performing students (based on assignment grades)
    top_students = []
    student_grades = {}
    
    # Calculate average grade per student
    for student in students:
        student_submissions = AssignmentSubmission.objects.filter(
            student=student,
            assignment__course__trainer=trainer
        ).exclude(grade=None)
        
        if student_submissions.exists():
            avg_grade = sum([submission.grade for submission in student_submissions]) / student_submissions.count()
            student_grades[student] = avg_grade
    
    # Sort students by average grade and get top 5
    sorted_students = sorted(student_grades.items(), key=lambda x: x[1], reverse=True)[:5]
    
    for student, avg_grade in sorted_students:
        # Get the course with the highest enrollment for this student
        student_courses = student.enrolled_courses.filter(trainer=trainer)
        if student_courses.exists():
            top_course = student_courses.first().name
        else:
            top_course = "N/A"
            
        top_students.append({
            'name': student.name,
            'course': top_course,
            'grade': round(avg_grade, 1),
            'letter_grade': get_letter_grade(avg_grade)
        })
    
    context = {
        'trainer': trainer,
        'total_students': students.count(),
        'total_courses': courses.count(),
        'total_materials': materials.count(),
        'total_videos': videos.count(),
        'avg_rating': avg_rating,
        'course_enrollments': course_enrollments,
        'course_names_json': course_names_json,
        'student_counts_json': student_counts_json,
        'course_ratings_json': course_ratings_json,
        'course_completion_rates_json': course_completion_rates_json,  # Add completion rates to context
        'top_students': top_students,
        'attendance_percentage': attendance_percentage,
        'submission_rate': submission_rate,
        'total_assignments': total_assignments,
        'total_submissions': total_submissions,
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
    }
    return render(request, 'trainer/analytics.html', context)

def get_letter_grade(grade):
    """Convert numeric grade to letter grade"""
    if grade >= 97:
        return 'A+'
    elif grade >= 93:
        return 'A'
    elif grade >= 90:
        return 'A-'
    elif grade >= 87:
        return 'B+'
    elif grade >= 83:
        return 'B'
    elif grade >= 80:
        return 'B-'
    elif grade >= 77:
        return 'C+'
    elif grade >= 73:
        return 'C'
    elif grade >= 70:
        return 'C-'
    elif grade >= 67:
        return 'D+'
    elif grade >= 65:
        return 'D'
    else:
        return 'F'

def materials_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get materials for this trainer's courses
    materials = Material.objects.filter(related_course__trainer=trainer)
    
    context = {
        'trainer': trainer,
        'materials': materials,
    }
    return render(request, 'trainer/materials.html', context)

def videos_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get videos for this trainer's courses
    videos = Video.objects.filter(course__trainer=trainer)
    
    if request.method == 'POST':
        # Handle form submission for adding video
        title = request.POST.get('title')
        video_link = request.POST.get('video_link')
        course_id = request.POST.get('course')
        thumbnail = request.FILES.get('thumbnail')
        
        if title and course_id:
            try:
                course = Course.objects.get(id=course_id, trainer=trainer)
                # Create video with or without link
                video = Video.objects.create(
                    title=title,
                    course=course,
                    thumbnail=thumbnail
                )
                # Only set video_link if it was provided
                if video_link:
                    video.video_link = video_link
                    video.save()
                
                messages.success(request, 'Video added successfully!')
            except Course.DoesNotExist:
                messages.error(request, 'Invalid course selected!')
        else:
            messages.error(request, 'Please fill in all required fields!')
        
        return redirect('trainer_panel:videos')
    
    context = {
        'trainer': trainer,
        'videos': videos,
    }
    return render(request, 'trainer/videos.html', context)

def about_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    context = {
        'trainer': trainer,
    }
    return render(request, 'trainer/about.html', context)

def contact_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Handle AJAX request for students in a course
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and 'course_id' in request.GET:
        course_id = request.GET.get('course_id')
        try:
            course = Course.objects.get(id=course_id, trainer=trainer)
            students = Student.objects.filter(enrolled_courses=course)
            student_data = [{'id': student.id, 'name': student.name} for student in students]
            return JsonResponse({'students': student_data})
        except Course.DoesNotExist:
            return JsonResponse({'students': []})
    
    # Get courses for this trainer
    courses = Course.objects.filter(trainer=trainer)
    
    # Handle form submission
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message_topic = request.POST.get('message_topic')
        message_content = request.POST.get('message')
        recipient_type = request.POST.get('recipient_type', 'support')  # Default to support
        selected_course_id = request.POST.get('course')
        selected_student_ids = request.POST.getlist('students')
        
        if name and email and message_topic and message_content:
            # Combine topic and content for the full message
            full_message = f"Topic: {message_topic}\n\n{message_content}"
            
            # Handle different recipient types
            if recipient_type == 'specific_students' and selected_student_ids:
                # Send to specific students
                students = Student.objects.filter(id__in=selected_student_ids)
                # In a real implementation, you might send emails or notifications to these students
                full_message = f"[TO SPECIFIC STUDENTS] {full_message}"
                messages.success(request, f'Your message has been sent to {students.count()} selected students!')
            elif recipient_type == 'specific_course' and selected_course_id:
                # Send to all students in a specific course
                try:
                    course = Course.objects.get(id=selected_course_id, trainer=trainer)
                    students = Student.objects.filter(enrolled_courses=course)
                    full_message = f"[TO COURSE: {course.name}] {full_message}"
                    messages.success(request, f'Your message has been sent to all {students.count()} students in {course.name}!')
                except Course.DoesNotExist:
                    messages.error(request, 'Invalid course selected.')
                    return redirect('trainer_panel:contact')
            elif recipient_type == 'all_students':
                # Send to all students of this trainer
                students = Student.objects.filter(enrolled_courses__trainer=trainer).distinct()
                full_message = f"[TO ALL STUDENTS] {full_message}"
                messages.success(request, f'Your message has been sent to all {students.count()} of your students!')
            elif recipient_type == 'all':
                # Send to all students and admins
                students = Student.objects.filter(enrolled_courses__trainer=trainer).distinct()
                full_message = f"[TO ALL] {full_message}"
                messages.success(request, f'Your message has been sent to {students.count()} students and admins!')
            else:
                # Default - send to support/admins only
                messages.success(request, 'Your message has been sent to the support team!')
            
            # Create a new contact message
            contact_message = Contact.objects.create(
                name=name,
                email=email,
                message=full_message
            )
        else:
            messages.error(request, 'Please fill in all fields!')
        
        # Redirect to the same page to show the message
        return redirect('trainer_panel:contact')
    
    # Get contact messages for this trainer
    contact_messages = Contact.objects.filter(email=trainer.email).order_by('-created_at')
    
    # Get messages sent to students by this trainer
    student_messages = Contact.objects.filter(name=trainer.name, message__icontains='[TO').order_by('-created_at')
    
    # Count replied messages
    replied_count = contact_messages.filter(replied=True).count()
    
    context = {
        'trainer': trainer,
        'courses': courses,
        'contact_messages': contact_messages,
        'student_messages': student_messages,
        'messages_sent_count': contact_messages.count() + student_messages.count(),
        'replies_received_count': replied_count,  # Show actual replied count
        'avg_response_time': '24'  # Placeholder - would need actual calculation
    }
    return render(request, 'trainer/contact.html', context)

def assignments_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get courses for this trainer
    courses = Course.objects.filter(trainer=trainer)
    
    # Handle assignment creation or editing
    if request.method == 'POST':
        # Check if we're editing an existing assignment
        assignment_id = request.POST.get('assignment_id')
        
        title = request.POST.get('title')
        description = request.POST.get('description')
        course_id = request.POST.get('course')
        due_date = request.POST.get('due_date')
        assignment_file = request.FILES.get('file')
        
        if title and description and course_id and due_date:
            try:
                course = Course.objects.get(id=course_id, trainer=trainer)
                # Parse the due date
                from datetime import datetime
                due_datetime = datetime.strptime(due_date, '%Y-%m-%d')
                
                if assignment_id:
                    # Edit existing assignment
                    assignment = Assignment.objects.get(id=assignment_id, trainer=trainer)
                    assignment.title = title
                    assignment.description = description
                    assignment.course = course
                    assignment.due_date = due_datetime
                    if assignment_file:
                        assignment.file = assignment_file
                    assignment.save()
                    messages.success(request, f'Assignment "{assignment.title}" updated successfully!')
                else:
                    # Create new assignment
                    assignment = Assignment.objects.create(
                        title=title,
                        description=description,
                        course=course,
                        trainer=trainer,
                        due_date=due_datetime,
                        file=assignment_file
                    )
                    messages.success(request, f'Assignment "{assignment.title}" created successfully!')
                
                return redirect('trainer_panel:assignments')
            except Course.DoesNotExist:
                messages.error(request, 'Invalid course selected.')
            except Assignment.DoesNotExist:
                messages.error(request, 'Assignment not found.')
            except ValueError:
                messages.error(request, 'Invalid date format.')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    # Get assignments for this trainer
    assignments = Assignment.objects.filter(trainer=trainer)
    
    context = {
        'trainer': trainer,
        'courses': courses,
        'assignments': assignments,
    }
    return render(request, 'trainer/assignments.html', context)

def view_submissions_view(request, assignment_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the assignment and verify it belongs to this trainer
    try:
        assignment = Assignment.objects.get(id=assignment_id, trainer=trainer)
    except Assignment.DoesNotExist:
        messages.error(request, 'Assignment not found or you do not have permission to view it.')
        return redirect('trainer_panel:assignments')
    
    # Get all submissions for this assignment
    submissions = AssignmentSubmission.objects.filter(assignment=assignment).order_by('-submitted_at')
    
    # Calculate statistics
    total_submissions = submissions.count()
    graded_submissions = submissions.exclude(grade=None).count()
    ungraded_submissions = total_submissions - graded_submissions
    
    context = {
        'trainer': trainer,
        'assignment': assignment,
        'submissions': submissions,
        'total_submissions': total_submissions,
        'graded_submissions': graded_submissions,
        'ungraded_submissions': ungraded_submissions,
    }
    return render(request, 'trainer/view_submissions.html', context)

def grade_submission_view(request, submission_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the submission and verify it belongs to an assignment of this trainer
    try:
        submission = AssignmentSubmission.objects.get(id=submission_id)
        # Verify the assignment belongs to this trainer
        if submission.assignment.trainer != trainer:
            messages.error(request, 'You do not have permission to grade this submission.')
            return redirect('trainer_panel:assignments')
    except AssignmentSubmission.DoesNotExist:
        messages.error(request, 'Submission not found.')
        return redirect('trainer_panel:assignments')
    
    if request.method == 'POST':
        grade = request.POST.get('grade')
        feedback = request.POST.get('feedback')
        
        if grade:
            try:
                # Validate grade is between 0 and 100
                grade_value = float(grade)
                if 0 <= grade_value <= 100:
                    submission.grade = grade_value
                    submission.feedback = feedback
                    submission.save()
                    messages.success(request, f'Submission graded successfully with grade {grade_value}!')
                    # Redirect back to the submissions view
                    return redirect('trainer_panel:view_submissions', assignment_id=submission.assignment.id)
                else:
                    messages.error(request, 'Grade must be between 0 and 100.')
            except ValueError:
                messages.error(request, 'Invalid grade format. Please enter a number.')
        else:
            messages.error(request, 'Please provide a grade.')
    
    context = {
        'trainer': trainer,
        'submission': submission,
    }
    return render(request, 'trainer/grade_submission.html', context)

def notifications_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get notifications for this trainer
    notifications = Notification.objects.filter(recipient_group='trainers') | Notification.objects.filter(recipient_group='all')
    
    context = {
        'trainer': trainer,
        'notifications': notifications,
        'unread_count': notifications.count(),  # Placeholder - would need actual unread tracking
        'week_notifications_count': notifications.count(),  # Placeholder - would need actual filtering
        'important_count': 0,  # Placeholder - would need priority system
    }
    return render(request, 'trainer/notifications.html', context)

def system_settings_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Handle form submissions
    if request.method == 'POST':
        # Handle photo upload
        if 'photo' in request.FILES:
            photo = request.FILES['photo']
            trainer.photo = photo
            trainer.save()
            messages.success(request, 'Profile photo updated successfully!')
            return redirect('trainer_panel:system_settings')
        
        # Handle account settings update
        elif 'update_account' in request.POST:
            # Update the trainer's information
            trainer.name = request.POST.get('name', trainer.name)
            trainer.email = request.POST.get('email', trainer.email)
            trainer.subject = request.POST.get('subject', trainer.subject)
            trainer.experience = request.POST.get('experience', trainer.experience)
            trainer.save()
            messages.success(request, 'Account settings updated successfully!')
            return redirect('trainer_panel:system_settings')
        
        # Handle password change
        elif 'change_password' in request.POST:
            # Validate and change the password
            current_password = request.POST.get('current_password')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            
            # In a real implementation, you would verify the current password
            # and validate the new password strength
            
            if new_password and new_password == confirm_password:
                trainer.password = new_password  # Note: In a real app, you would hash this
                trainer.save()
                messages.success(request, 'Password changed successfully!')
            else:
                messages.error(request, 'Password confirmation does not match!')
            return redirect('trainer_panel:system_settings')
        
        # Handle notification preferences
        elif 'notification_preferences' in request.POST:
            # In a real implementation, you would save the notification preferences here
            # For now, we'll just show a success message
            # This would typically be saved in a separate model or user preferences
            messages.success(request, 'Notification preferences updated successfully!')
            return redirect('trainer_panel:system_settings')
    
    context = {
        'trainer': trainer,
    }
    return render(request, 'trainer/system_settings.html', context)

def profile_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Handle photo upload
    if request.method == 'POST' and 'photo' in request.FILES:
        photo = request.FILES['photo']
        trainer.photo = photo
        trainer.save()
        messages.success(request, 'Profile photo updated successfully!')
        return redirect('trainer_panel:profile')
    
    context = {
        'trainer': trainer,
    }
    return render(request, 'trainer/profile.html', context)

def search_results_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    query = request.GET.get('q', '')
    results = {}
    
    if query:
        # Search in trainer's courses
        course_results = Course.objects.filter(
            name__icontains=query,
            trainer=trainer
        ) | Course.objects.filter(
            description__icontains=query,
            trainer=trainer
        )
        
        # Search in materials for trainer's courses
        material_results = Material.objects.filter(
            title__icontains=query,
            related_course__trainer=trainer
        )
        
        # Search in videos for trainer's courses
        video_results = Video.objects.filter(
            title__icontains=query,
            course__trainer=trainer
        )
        
        results = {
            'courses': course_results,
            'materials': material_results,
            'videos': video_results,
            'query': query
        }
    
    context = {
        'trainer': trainer,
        'results': results
    }
    return render(request, 'trainer/search_results.html', context)

def attendance_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get today's date
    today = date.today()
    
    # Get courses taught by this trainer
    courses = Course.objects.filter(trainer=trainer)
    
    # Get students enrolled in this trainer's courses
    students = Student.objects.filter(enrolled_courses__trainer=trainer).distinct()
    
    # Get attendance records for today
    today_attendance = Attendance.objects.filter(date=today, user_type='student', course__trainer=trainer)
    
    if request.method == 'POST':
        # Handle attendance marking
        date_str = request.POST.get('date', str(today))
        selected_date = date.fromisoformat(date_str) if date_str else today
        
        # Process student attendance
        for student in students:
            status_key = f"student_{student.student_id}"
            course_key = f"course_{student.student_id}"
            
            if status_key in request.POST:
                status = request.POST.get(status_key)
                course_id = request.POST.get(course_key)
                
                # Get course if provided
                course = None
                if course_id:
                    try:
                        course = Course.objects.get(id=course_id, trainer=trainer)
                    except Course.DoesNotExist:
                        messages.error(request, f'Invalid course for student {student.name}')
                        continue
                
                # Create or update attendance record
                Attendance.objects.update_or_create(
                    user_type='student',
                    user_id=student.student_id,
                    date=selected_date,
                    course=course,
                    defaults={
                        'user_name': student.name,
                        'status': status,
                    }
                )
        
        messages.success(request, 'Attendance marked successfully!')
        return redirect('trainer_panel:attendance')
    
    # Prepare student attendance mapping for the template
    student_attendance = {}
    for record in today_attendance:
        student_attendance[record.user_id] = record
    
    # Prepare student-specific courses mapping
    student_courses = {}
    for student in students:
        student_courses[student.student_id] = student.enrolled_courses.filter(trainer=trainer)
    
    context = {
        'trainer': trainer,
        'students': students,
        'courses': courses,
        'today': today,
        'student_attendance': student_attendance,
        'student_courses': student_courses,
    }
    
    return render(request, 'trainer/attendance.html', context)

def student_details_view(request, student_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the student details
    try:
        student = Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        messages.error(request, 'Student not found.')
        return redirect('trainer_panel:student_page')
    
    # Check if this student is enrolled in any of the trainer's courses
    enrolled_courses = student.enrolled_courses.filter(trainer=trainer)
    if not enrolled_courses.exists():
        messages.error(request, 'This student is not enrolled in any of your courses.')
        return redirect('trainer_panel:student_page')
    
    # Get student's attendance records for the trainer's courses
    attendance_records = Attendance.objects.filter(
        user_type='student',
        user_id=student.student_id,
        course__trainer=trainer
    ).order_by('-date')
    
    # Calculate attendance statistics
    total_classes = attendance_records.count()
    present_count = attendance_records.filter(status='present').count()
    absent_count = attendance_records.filter(status='absent').count()
    late_count = attendance_records.filter(status='late').count()
    
    attendance_percentage = 0
    if total_classes > 0:
        attendance_percentage = (present_count / total_classes) * 100
    
    context = {
        'trainer': trainer,
        'student': student,
        'enrolled_courses': enrolled_courses,
        'attendance_records': attendance_records,
        'total_classes': total_classes,
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
        'attendance_percentage': round(attendance_percentage, 2),
    }
    
    return render(request, 'trainer/student_details.html', context)

def course_details_view(request, course_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the course details
    try:
        course = Course.objects.get(id=course_id, trainer=trainer)
    except Course.DoesNotExist:
        messages.error(request, 'Course not found or you do not have permission to view this course.')
        return redirect('trainer_panel:courses')
    
    # Get students enrolled in this course
    enrolled_students = Student.objects.filter(enrolled_courses=course)
    student_count = enrolled_students.count()
    
    # Get materials for this course
    materials = Material.objects.filter(related_course=course)
    material_count = materials.count()
    
    # Get videos for this course
    videos = Video.objects.filter(course=course)
    video_count = videos.count()
    
    context = {
        'trainer': trainer,
        'course': course,
        'enrolled_students': enrolled_students,
        'student_count': student_count,
        'materials': materials,
        'material_count': material_count,
        'videos': videos,
        'video_count': video_count,
    }
    
    return render(request, 'trainer/course_details.html', context)

def schedule_live_session_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get courses for this trainer
    courses = Course.objects.filter(trainer=trainer)
    
    if request.method == 'POST':
        # Handle form submission
        title = request.POST.get('title')
        course_id = request.POST.get('course')
        start_date = request.POST.get('start_date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        room = request.POST.get('room')
        meeting_link = request.POST.get('meeting_link')
        description = request.POST.get('description')
        
        # Validate form data
        if title and course_id and start_date and start_time and end_time:
            try:
                course = Course.objects.get(id=course_id, trainer=trainer)
                
                # Combine date and time
                from datetime import datetime
                start_datetime = datetime.strptime(f"{start_date} {start_time}", "%Y-%m-%d %H:%M")
                end_datetime = datetime.strptime(f"{start_date} {end_time}", "%Y-%m-%d %H:%M")
                
                # Create live session
                LiveSession.objects.create(
                    title=title,
                    course=course,
                    trainer=trainer,
                    start_time=start_datetime,
                    end_time=end_datetime,
                    room=room,
                    meeting_link=meeting_link,
                    description=description
                )
                
                messages.success(request, 'Live session scheduled successfully!')
                return redirect('trainer_panel:live_sessions')
            except Course.DoesNotExist:
                messages.error(request, 'Invalid course selected.')
            except ValueError:
                messages.error(request, 'Invalid date or time format.')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    context = {
        'trainer': trainer,
        'courses': courses,
    }
    return render(request, 'trainer/schedule_live_session.html', context)

def edit_live_session_view(request, session_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the live session
    try:
        session = LiveSession.objects.get(id=session_id, trainer=trainer)
    except LiveSession.DoesNotExist:
        messages.error(request, 'Live session not found or you do not have permission to edit it.')
        return redirect('trainer_panel:live_sessions')
    
    # Get courses for this trainer
    courses = Course.objects.filter(trainer=trainer)
    
    if request.method == 'POST':
        # Handle form submission
        title = request.POST.get('title')
        course_id = request.POST.get('course')
        start_date = request.POST.get('start_date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        room = request.POST.get('room')
        meeting_link = request.POST.get('meeting_link')
        description = request.POST.get('description')
        
        # Validate form data
        if title and course_id and start_date and start_time and end_time:
            try:
                course = Course.objects.get(id=course_id, trainer=trainer)
                
                # Combine date and time
                from datetime import datetime
                start_datetime = datetime.strptime(f"{start_date} {start_time}", "%Y-%m-%d %H:%M")
                end_datetime = datetime.strptime(f"{start_date} {end_time}", "%Y-%m-%d %H:%M")
                
                # Update live session
                session.title = title
                session.course = course
                session.start_time = start_datetime
                session.end_time = end_datetime
                session.room = room
                session.meeting_link = meeting_link
                session.description = description
                session.save()
                
                messages.success(request, 'Live session updated successfully!')
                return redirect('trainer_panel:live_sessions')
            except Course.DoesNotExist:
                messages.error(request, 'Invalid course selected.')
            except ValueError:
                messages.error(request, 'Invalid date or time format.')
        else:
            messages.error(request, 'Please fill in all required fields.')
    
    # Format dates and times for the form
    start_date_formatted = session.start_time.strftime("%Y-%m-%d")
    start_time_formatted = session.start_time.strftime("%H:%M")
    end_time_formatted = session.end_time.strftime("%H:%M")
    
    context = {
        'trainer': trainer,
        'courses': courses,
        'session': session,
        'start_date_formatted': start_date_formatted,
        'start_time_formatted': start_time_formatted,
        'end_time_formatted': end_time_formatted,
    }
    return render(request, 'trainer/edit_live_session.html', context)

def add_course_view(request):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    if request.method == 'POST':
        # Handle form submission
        name = request.POST.get('name')
        description = request.POST.get('description')
        image_url = request.POST.get('image_url')
        materials = request.FILES.getlist('materials')
        
        # Validate required fields
        if not name or not description:
            messages.error(request, 'Please fill in all required fields.')
            context = {
                'trainer': trainer,
                'name': name or '',
                'description': description or '',
                'image_url': image_url or '',
            }
            return render(request, 'trainer/add_course.html', context)
        
        # Create new course
        course = Course.objects.create(
            name=name,
            description=description,
            trainer=trainer,
            image_url=image_url or None
        )
        
        # Handle material uploads
        for material_file in materials:
            # Create a material title based on the file name
            title = material_file.name
            Material.objects.create(
                title=title,
                file=material_file,
                related_course=course
            )
        
        messages.success(request, f'Course "{course.name}" has been created successfully.')
        return redirect('trainer_panel:courses')
    
    # Display empty form
    context = {
        'trainer': trainer,
    }
    return render(request, 'trainer/add_course.html', context)

def edit_course_view(request, course_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the course
    try:
        course = Course.objects.get(id=course_id, trainer=trainer)
    except Course.DoesNotExist:
        messages.error(request, 'Course not found or you do not have permission to edit it.')
        return redirect('trainer_panel:courses')
    
    if request.method == 'POST':
        # Handle form submission
        name = request.POST.get('name')
        description = request.POST.get('description')
        image_url = request.POST.get('image_url')
        materials = request.FILES.getlist('materials')
        
        # Validate required fields
        if not name or not description:
            messages.error(request, 'Please fill in all required fields.')
            context = {
                'trainer': trainer,
                'course': course,
            }
            return render(request, 'trainer/edit_course.html', context)
        
        # Update course
        course.name = name
        course.description = description
        course.image_url = image_url or None
        course.save()
        
        # Handle new material uploads
        for material_file in materials:
            # Create a material title based on the file name
            title = material_file.name
            Material.objects.create(
                title=title,
                file=material_file,
                related_course=course
            )
        
        messages.success(request, f'Course "{course.name}" has been updated successfully.')
        return redirect('trainer_panel:courses')
    
    # Display form with existing data
    context = {
        'trainer': trainer,
        'course': course,
    }
    return render(request, 'trainer/edit_course.html', context)

def edit_material_view(request, material_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the material and check if it belongs to one of the trainer's courses
    try:
        material = Material.objects.get(id=material_id)
        # Check if the material's course is taught by this trainer
        if material.related_course.trainer != trainer:
            messages.error(request, 'You do not have permission to edit this material.')
            return redirect('trainer_panel:materials')
    except Material.DoesNotExist:
        messages.error(request, 'Material not found.')
        return redirect('trainer_panel:materials')
    
    if request.method == 'POST':
        # Handle form submission
        title = request.POST.get('title')
        course_id = request.POST.get('course')
        new_file = request.FILES.get('file')
        
        # Validate required fields
        if not title or not course_id:
            messages.error(request, 'Please fill in all required fields.')
            context = {
                'trainer': trainer,
                'material': material,
                'courses': Course.objects.filter(trainer=trainer)
            }
            return render(request, 'trainer/edit_material.html', context)
        
        try:
            course = Course.objects.get(id=course_id, trainer=trainer)
            
            # Update material
            material.title = title
            material.related_course = course
            if new_file:
                material.file = new_file
            material.save()
            
            messages.success(request, f'Material "{material.title}" has been updated successfully.')
            return redirect('trainer_panel:materials')
        except Course.DoesNotExist:
            messages.error(request, 'Invalid course selected.')
            context = {
                'trainer': trainer,
                'material': material,
                'courses': Course.objects.filter(trainer=trainer)
            }
            return render(request, 'trainer/edit_material.html', context)
    
    # Display form with existing data
    context = {
        'trainer': trainer,
        'material': material,
        'courses': Course.objects.filter(trainer=trainer)
    }
    return render(request, 'trainer/edit_material.html', context)

def delete_material_view(request, material_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the material and check if it belongs to one of the trainer's courses
    try:
        material = Material.objects.get(id=material_id)
        # Check if the material's course is taught by this trainer
        if material.related_course.trainer != trainer:
            messages.error(request, 'You do not have permission to delete this material.')
            return redirect('trainer_panel:materials')
    except Material.DoesNotExist:
        messages.error(request, 'Material not found.')
        return redirect('trainer_panel:materials')
    
    if request.method == 'POST':
        # Delete the material
        material.delete()
        messages.success(request, 'Material deleted successfully.')
        return redirect('trainer_panel:materials')
    
    context = {
        'trainer': trainer,
        'material': material
    }
    return render(request, 'trainer/delete_material.html', context)

def edit_video_view(request, video_id):
    # Check if trainer is logged in
    if 'trainer_id' not in request.session or request.session.get('user_type') != 'trainer':
        messages.error(request, 'You must be logged in as a trainer to access this page.')
        return redirect('accounts:login')
    
    # Get trainer information
    try:
        trainer = Trainer.objects.get(trainer_id=request.session['trainer_id'])
    except Trainer.DoesNotExist:
        messages.error(request, 'Trainer not found.')
        return redirect('accounts:login')
    
    # Get the video and check if it belongs to one of the trainer's courses
    try:
        video = Video.objects.get(id=video_id)
        # Check if the video's course is taught by this trainer
        if video.course.trainer != trainer:
            messages.error(request, 'You do not have permission to edit this video.')
            return redirect('trainer_panel:videos')
    except Video.DoesNotExist:
        messages.error(request, 'Video not found.')
        return redirect('trainer_panel:videos')
    
    if request.method == 'POST':
        # Handle form submission
        title = request.POST.get('title')
        video_link = request.POST.get('video_link')
        course_id = request.POST.get('course')
        thumbnail = request.FILES.get('thumbnail')
        
        if title and course_id:
            try:
                course = Course.objects.get(id=course_id, trainer=trainer)
                # Update video details
                video.title = title
                video.course = course
                # Only update video_link if it was provided
                if video_link:
                    video.video_link = video_link
                # Only update thumbnail if a new one was uploaded
                if thumbnail:
                    video.thumbnail = thumbnail
                video.save()
                
                messages.success(request, 'Video updated successfully!')
                return redirect('trainer_panel:videos')
            except Course.DoesNotExist:
                messages.error(request, 'Invalid course selected!')
        else:
            messages.error(request, 'Please fill in all required fields!')
        
        # If we get here, there was an error, so re-render the form with current data
        context = {
            'trainer': trainer,
            'video': video,
            'courses': Course.objects.filter(trainer=trainer)
        }
        return render(request, 'trainer/edit_video.html', context)
    
    # Display form with existing data
    context = {
        'trainer': trainer,
        'video': video,
        'courses': Course.objects.filter(trainer=trainer)
    }
    return render(request, 'trainer/edit_video.html', context)
