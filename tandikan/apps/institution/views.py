"""Views for Institution & Configuration."""

from rest_framework import viewsets, mixins
from apps.core.permissions import IsUniversityAdmin, IsSystemAdmin
from .models import (
    AcademicInstitution, AcademicYearTerm, EnrollmentPeriod,
    AddDropChangePeriod, GradeEncodingPeriod, ScholarshipProvider,
    RegistrationConfig,
)
from .serializers import (
    AcademicInstitutionSerializer, AcademicYearTermSerializer,
    EnrollmentPeriodSerializer, AddDropChangePeriodSerializer,
    GradeEncodingPeriodSerializer, ScholarshipProviderSerializer,
    RegistrationConfigSerializer,
)


class AcademicInstitutionViewSet(
    mixins.RetrieveModelMixin, mixins.UpdateModelMixin,
    mixins.ListModelMixin, viewsets.GenericViewSet
):
    """GET/PUT /api/v1/setup/institution/"""
    queryset = AcademicInstitution.objects.all()
    serializer_class = AcademicInstitutionSerializer
    permission_classes = [IsUniversityAdmin]


class AcademicYearTermViewSet(viewsets.ModelViewSet):
    """GET/POST /api/v1/setup/academic-year-terms/"""
    queryset = AcademicYearTerm.objects.all()
    serializer_class = AcademicYearTermSerializer
    permission_classes = [IsUniversityAdmin]
    filterset_fields = ['academic_year', 'term', 'is_active']


class EnrollmentPeriodViewSet(viewsets.ModelViewSet):
    """GET/POST /api/v1/setup/enrollment-periods/"""
    queryset = EnrollmentPeriod.objects.all()
    serializer_class = EnrollmentPeriodSerializer
    permission_classes = [IsUniversityAdmin]


class RegistrationConfigViewSet(viewsets.ModelViewSet):
    """GET/POST /api/v1/setup/registration-config/"""
    queryset = RegistrationConfig.objects.all()
    serializer_class = RegistrationConfigSerializer
    permission_classes = [IsSystemAdmin]


class ScholarshipProviderViewSet(viewsets.ModelViewSet):
    """CRUD for scholarship providers."""
    queryset = ScholarshipProvider.objects.all()
    serializer_class = ScholarshipProviderSerializer
    permission_classes = [IsUniversityAdmin]
    filterset_fields = ['group']
    search_fields = ['name', 'acronym', 'code']
