from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import connection


class MonthlyRevenueReport(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        year = request.query_params.get('year')
        month = request.query_params.get('month')
        organization_id = request.query_params.get('organization_id')
        
        if request.user.role != 'superadmin':
            organization_id = request.user.organization_id
        
        if not year or not month:
            return Response({
                'error': 'year and month parameters are required'
            }, status=400)
        
        