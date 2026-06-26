from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SubjectViewSet, ProgramCurriculumViewSet, CourseOutlineEntryViewSet

router = DefaultRouter()
router.register(r'subjects', SubjectViewSet)
router.register(r'curricula', ProgramCurriculumViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('curricula/<int:curriculum_pk>/course-outline/',
         CourseOutlineEntryViewSet.as_view({'get': 'list', 'post': 'create'}),
         name='course-outline-list'),
]
