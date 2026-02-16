from django.shortcuts import render
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets
from ClaimsFlow.permissions import CanViewOrganizationData
from .serializers import PracticeSerializer
from .models import Practice


# Create your views here.
class PracticeViewSet(viewsets.ModelViewSet):
    serializer_class = PracticeSerializer
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return Practice.objects.all()
        return Practice.objects.filter(organization_id=user.organization_id)
    
    def perform_create(self, serializer):
        serializer.save(organization_id=self.request.user.organization_id)

