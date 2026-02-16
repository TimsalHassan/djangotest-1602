from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from ClaimsFlow.permissions import CanViewOrganizationData
from .serializers import PatientSerializer
from .models import Patient

# Create your views here.
class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return Patient.objects.all()
        return Patient.objects.filter(organization_id=user.organization_id)
    
    def perform_create(self, serializer):
        serializer.save(organization_id=self.request.user.organization_id)
