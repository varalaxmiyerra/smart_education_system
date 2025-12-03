from django.urls import path
from . import views

app_name = 'student_panel'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('live-sessions/', views.live_sessions_view, name='live_sessions'),
    path('courses/', views.courses_view, name='courses'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('materials/', views.materials_view, name='materials'),
    path('videos/', views.videos_view, name='videos'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('assignments/', views.assignments_view, name='assignments'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('settings/', views.system_settings_view, name='system_settings'),
    path('profile/', views.profile_view, name='profile'),
    path('search/', views.search_results_view, name='search_results'),
    path('attendance/', views.attendance_view, name='attendance'),
]