"""
Bintanong 503 Stub — POST /api/v1/bintanong/query/
Returns 503 SERVICE_UNAVAILABLE until Bintanong (Phase 3) is connected.

Wire-in checklist (plan.md lines 903-909):
1. Replace stub with actual Bintanong service URL
2. Update tools/bintanong.ts in Mynah
3. Add Bintanong to Mynah's tool router
4. Test policy queries
5. Remove fallback message
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bintanong_query(request):
    """
    POST /api/v1/bintanong/query/
    Stub endpoint — returns 503 until Bintanong is online.
    """
    return Response(
        {
            'status': 'service_unavailable',
            'message': 'Bintanong academic intelligence service is not yet available. '
                       'This endpoint will be activated when Phase 3 (Bintanong) is connected.',
            'fallback': 'For academic policy questions, please contact the Registrar\'s Office '
                        'or visit the university website.',
        },
        status=status.HTTP_503_SERVICE_UNAVAILABLE
    )
