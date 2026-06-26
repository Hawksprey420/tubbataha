from django.urls import path
from . import views

urlpatterns = [
    path('enrollment-eligibility/<str:student_id>/',
         views.enrollment_eligibility, name='ai-enrollment-eligibility'),
    path('curriculum-status/<str:student_id>/',
         views.curriculum_status, name='ai-curriculum-status'),
    path('enrollment-period/active/',
         views.active_enrollment_period, name='ai-enrollment-period'),
    path('prerequisites/<int:subject_id>/',
         views.prerequisites, name='ai-prerequisites'),
    path('student-balance/<str:student_id>/',
         views.student_balance, name='ai-student-balance'),
]
