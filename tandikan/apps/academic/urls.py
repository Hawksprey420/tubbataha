from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (CollegeViewSet, AcademicProgramViewSet,
                    MajorDisciplineViewSet, MajorDisciplineGroupViewSet)

router = DefaultRouter()
router.register(r'colleges', CollegeViewSet)
router.register(r'academic-programs', AcademicProgramViewSet)
router.register(r'major-disciplines', MajorDisciplineViewSet)
router.register(r'major-discipline-groups', MajorDisciplineGroupViewSet)

urlpatterns = [path('', include(router.urls))]
