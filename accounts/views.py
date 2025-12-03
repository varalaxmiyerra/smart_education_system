from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from admin_panel.models import Trainer, Student

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user_type = request.POST.get('user_type', 'admin')
        
        if user_type == 'admin':
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('admin_panel:dashboard')
            else:
                messages.error(request, 'Invalid admin username or password.')
        elif user_type == 'trainer':
            try:
                trainer = Trainer.objects.get(trainer_id=username)
                if trainer.password == password:
                    # For simplicity, we're using session to store trainer info
                    request.session['trainer_id'] = trainer.trainer_id
                    request.session['user_type'] = 'trainer'
                    return redirect('trainer_panel:dashboard')  # This will be implemented later
                else:
                    messages.error(request, 'Invalid trainer ID or password.')
            except Trainer.DoesNotExist:
                messages.error(request, 'Invalid trainer ID or password.')
        elif user_type == 'student':
            try:
                student = Student.objects.get(student_id=username)
                if student.password == password:
                    # For simplicity, we're using session to store student info
                    request.session['student_id'] = student.student_id
                    request.session['user_type'] = 'student'
                    return redirect('student_panel:dashboard')  # This will be implemented later
                else:
                    messages.error(request, 'Invalid student ID or password.')
            except Student.DoesNotExist:
                messages.error(request, 'Invalid student ID or password.')
    
    return render(request, 'admin/login.html')

@login_required
def logout_view(request):
    logout(request)
    # Clear session data
    if 'trainer_id' in request.session:
        del request.session['trainer_id']
        del request.session['user_type']
    if 'student_id' in request.session:
        del request.session['student_id']
        del request.session['user_type']
    
    messages.success(request, 'You have been logged out successfully.')
    return redirect('accounts:login')