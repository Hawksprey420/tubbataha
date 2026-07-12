from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GradeSheetViewSet, GradeFormatViewSet, GradePointViewSet

router = DefaultRouter()
router.register(r'grade-sheets', GradeSheetViewSet)
router.register(r'grade-formats', GradeFormatViewSet)
router.register(r'grade-points', GradePointViewSet)

urlpatterns = [path('', include(router.urls))]
