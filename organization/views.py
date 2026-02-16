from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Organization
from .serializers import OrganizationSerializer

# Create your views here.

class OrganizationViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return Organization.objects.all()
        elif user.organization:
            return Organization.objects.filter(id=user.organization_id)
        return Organization.objects.none()
    
    def get_permissions(self):
        # if self.action in ['create', 'destroy']:
        #     permission_classes = [IsSuperAdmin]
        if self.action in ['update', 'partial_update']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

