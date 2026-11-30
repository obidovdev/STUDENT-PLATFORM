from django.urls import path
from django.contrib.auth.views import LoginView
from .views import *

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('verify/', VerifyView.as_view(), name='verify'),
    path('', LoginView.as_view(template_name='users/login.html', next_page='profile'), name='login'),
    path('profile/', profile_view, name='profile'),
    path('profile/edit/', edit_profile_view, name='edit_profile'),
    path('lessons/', lessons_view, name='lessons'),
    path('teacher/', teacher_dashboard_view, name='teacher_dashboard'),
    path('lessons/<int:lesson_id>/attendance/', attendance_view, name='attendance'),
]