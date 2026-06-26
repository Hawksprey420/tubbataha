from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EnrollmentRecordViewSet

router = DefaultRouter()
router.register(r'enrollment', EnrollmentRecordViewSet)

urlpatterns = [path('', include(router.urls))]
