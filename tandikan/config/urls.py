"""
Project Tubbataha — Tandikan URL Configuration
All API endpoints under /api/v1/
"""

from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),

    # API v1
    path('api/v1/setup/', include('apps.institution.urls')),
    path('api/v1/', include('apps.academic.urls')),
    path('api/v1/', include('apps.curriculum.urls')),
    path('api/v1/', include('apps.people.urls')),
    path('api/v1/', include('apps.sections.urls')),
    path('api/v1/admissions/', include('apps.admission.urls')),
    path('api/v1/', include('apps.enrollment.urls')),
    path('api/v1/accounting/', include('apps.accounting.urls')),
    path('api/v1/grades/', include('apps.grades.urls')),
    path('api/v1/cashier/', include('apps.cashier.urls')),
    path('api/v1/ai/', include('apps.ai.urls')),
    path('api/v1/bintanong/', include('apps.bintanong_stub.urls')),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # DRF Browsable API auth
    path('api-auth/', include('rest_framework.urls')),
]

# Admin site customization
admin.site.site_header = '🦅 Tandikan — Project Tubbataha'
admin.site.site_title = 'Tandikan Admin'
admin.site.index_title = 'Student Information System'
