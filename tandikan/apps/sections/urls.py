from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RoomViewSet, ClassSectionViewSet

router = DefaultRouter()
router.register(r'rooms', RoomViewSet)
router.register(r'sections', ClassSectionViewSet)

urlpatterns = [path('', include(router.urls))]
