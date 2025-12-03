from django.urls import path
from . import views

app_name = 'trainer_panel'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('student-page/', views.student_page_view, name='student_page'),
    path('student-details/<int:student_id>/', views.student_details_view, name='student_details'),
    path('live-sessions/', views.live_sessions_view, name='live_sessions'),
    path('live-sessions/schedule/', views.schedule_live_session_view, name='schedule_live_session'),
    path('live-sessions/edit/<int:session_id>/', views.edit_live_session_view, name='edit_live_session'),
    path('courses/', views.courses_view, name='courses'),
    path('courses/add/', views.add_course_view, name='add_course'),
    path('courses/edit/<int:course_id>/', views.edit_course_view, name='edit_course'),
    path('course-details/<int:course_id>/', views.course_details_view, name='course_details'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('materials/', views.materials_view, name='materials'),
    path('materials/edit/<int:material_id>/', views.edit_material_view, name='edit_material'),
    path('materials/delete/<int:material_id>/', views.delete_material_view, name='delete_material'),
    path('videos/', views.videos_view, name='videos'),
    path('videos/edit/<int:video_id>/', views.edit_video_view, name='edit_video'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('assignments/', views.assignments_view, name='assignments'),
    path('assignments/<int:assignment_id>/submissions/', views.view_submissions_view, name='view_submissions'),
    path('submissions/<int:submission_id>/grade/', views.grade_submission_view, name='grade_submission'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('settings/', views.system_settings_view, name='system_settings'),
    path('profile/', views.profile_view, name='profile'),
    path('search/', views.search_results_view, name='search_results'),
    path('attendance/', views.attendance_view, name='attendance'),
]