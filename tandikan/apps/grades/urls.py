from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GradeSheetViewSet

router = DefaultRouter()
router.register(r'grade-sheets', GradeSheetViewSet)

urlpatterns = [path('', include(router.urls))]
