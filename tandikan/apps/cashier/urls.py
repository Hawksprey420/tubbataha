from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (PaymentViewSet, OfficialReceiptViewSet,
                    CashierSessionViewSet, CashCountSheetViewSet)

router = DefaultRouter()
router.register(r'payments', PaymentViewSet)
router.register(r'receipts', OfficialReceiptViewSet)
router.register(r'sessions', CashierSessionViewSet)
router.register(r'cash-count-sheets', CashCountSheetViewSet)

urlpatterns = [path('', include(router.urls))]
