from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CollegeViewSet, AcademicProgramViewSet, MajorDisciplineViewSet

router = DefaultRouter()
router.register(r'colleges', CollegeViewSet)
router.register(r'academic-programs', AcademicProgramViewSet)
router.register(r'major-disciplines', MajorDisciplineViewSet)

urlpatterns = [path('', include(router.urls))]
