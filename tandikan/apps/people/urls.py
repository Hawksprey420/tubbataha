from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EmployeeViewSet, FacultyViewSet, StudentViewSet, StudentProfileViewSet

router = DefaultRouter()
router.register(r'employees', EmployeeViewSet)
router.register(r'faculty', FacultyViewSet)
router.register(r'students', StudentViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('students/<str:student__student_id>/profile/',
         StudentProfileViewSet.as_view({'get': 'retrieve', 'put': 'update'}),
         name='student-profile'),
]
