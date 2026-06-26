"""Serializers for Institution & Configuration."""

from rest_framework import serializers
from .models import (
    AcademicInstitution, AcademicYearTerm, EnrollmentPeriod,
    AddDropChangePeriod, GradeEncodingPeriod, ScholarshipProvider,
    RegistrationConfig,
)


class AcademicInstitutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicInstitution
        fields = '__all__'


class EnrollmentPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnrollmentPeriod
        fields = '__all__'


class AddDropChangePeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddDropChangePeriod
        fields = '__all__'


class GradeEncodingPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeEncodingPeriod
        fields = '__all__'


class AcademicYearTermSerializer(serializers.ModelSerializer):
    enrollment_period = EnrollmentPeriodSerializer(read_only=True)
    add_drop_change_period = AddDropChangePeriodSerializer(read_only=True)
    grade_encoding_period = GradeEncodingPeriodSerializer(read_only=True)

    class Meta:
        model = AcademicYearTerm
        fields = '__all__'


class ScholarshipProviderSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScholarshipProvider
        fields = '__all__'


class RegistrationConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistrationConfig
        fields = '__all__'
