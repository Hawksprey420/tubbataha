"""URL configuration for Institution & Configuration."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'institution', views.AcademicInstitutionViewSet)
router.register(r'academic-year-terms', views.AcademicYearTermViewSet)
router.register(r'enrollment-periods', views.EnrollmentPeriodViewSet)
router.register(r'registration-config', views.RegistrationConfigViewSet)
router.register(r'scholarship-providers', views.ScholarshipProviderViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
