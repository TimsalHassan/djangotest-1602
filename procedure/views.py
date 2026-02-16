from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from ClaimsFlow.permissions import CanViewOrganizationData
from .models import Procedure
from .serializers import ProcedureSerializer

# Create your views here.
class ProcedureViewSet(viewsets.ModelViewSet):
    serializer_class = ProcedureSerializer
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    
    def get_queryset(self):
        user = self.request.user
        queryset = Procedure.objects.select_related('claim')
        
        if user.role != 'superadmin':
            queryset = queryset.filter(claim__organization_id=user.organization_id)
        return queryset
    
    def perform_create(self, serializer):
        serializer.save()

