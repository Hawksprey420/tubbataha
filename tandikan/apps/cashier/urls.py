from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentViewSet, OfficialReceiptViewSet

router = DefaultRouter()
router.register(r'payments', PaymentViewSet)
router.register(r'receipts', OfficialReceiptViewSet)

urlpatterns = [path('', include(router.urls))]
