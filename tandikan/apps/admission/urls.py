from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ApplicantViewSet, CETResultViewSet, rankings

router = DefaultRouter()
router.register(r'applicants', ApplicantViewSet)
router.register(r'cet-results', CETResultViewSet)

urlpatterns = [
    path('rankings/', rankings, name='admission-rankings'),
    path('', include(router.urls)),
]
