from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (ChartOfAccountViewSet, FeeTemplateViewSet, AssessmentViewSet,
                    StudentLedgerViewSet, StudentClearanceViewSet, ExaminationPermitViewSet,
                    SubjectSpecialFeeViewSet, PromissoryNoteViewSet, DebitCreditMemoViewSet)

router = DefaultRouter()
router.register(r'chart-of-accounts', ChartOfAccountViewSet)
router.register(r'fee-templates', FeeTemplateViewSet)
router.register(r'assessments', AssessmentViewSet)
router.register(r'special-fees', SubjectSpecialFeeViewSet)
router.register(r'promissory-notes', PromissoryNoteViewSet)
router.register(r'memos', DebitCreditMemoViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('students/<str:student_pk>/ledger/',
         StudentLedgerViewSet.as_view({'get': 'list'}), name='student-ledger'),
    path('students/<str:student_pk>/clearance/',
         StudentClearanceViewSet.as_view({'get': 'list', 'post': 'create'}), name='student-clearance'),
    path('students/<str:student_pk>/exam-permit/',
         ExaminationPermitViewSet.as_view({'get': 'list'}), name='student-exam-permit'),
]
