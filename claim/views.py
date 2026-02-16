from django.db import transaction
from django.db.models import Count
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from ClaimsFlow.permissions import CanViewOrganizationData
from .serializers import ClaimDetailSerializer, ClaimListSerializer, ClaimCreateUpdateSerializer
from .models import Claim

# Create your views here.
class ClaimViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ClaimDetailSerializer
        elif self.action == 'list':
            return ClaimListSerializer
        else:
            return ClaimCreateUpdateSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = Claim.objects.prefetch_related('procedures', 'payments')
        
        if user.role != 'superadmin':
            queryset = queryset.filter(organization_id=user.organization_id)
        
        # Support date range filtering
        from_date = self.request.query_params.get('from_date')
        to_date = self.request.query_params.get('to_date')
        
        if from_date:
            queryset = queryset.filter(service_date__gte=from_date)
        if to_date:
            queryset = queryset.filter(service_date__lte=to_date)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(organization_id=self.request.user.organization_id)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    @transaction.atomic
    def submit(self, request, pk=None):
        claim = self.get_object()
        
        if claim.status != 'pending':
            return Response(
                {'error': f'Cannot submit a {claim.status} claim'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        claim.status = 'submitted'
        claim.submitted_date = timezone.now().date()
        claim.save()
        
        serializer = self.get_serializer(claim)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    @transaction.atomic
    def approve(self, request, pk=None):
        claim = self.get_object()
        approved_amount = request.data.get('approved_amount')
        
        if not approved_amount:
            return Response(
                {'error': 'approved_amount is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        claim.status = 'approved'
        claim.approved_amount = approved_amount
        claim.approval_date = timezone.now().date()
        claim.save()
        
        serializer = self.get_serializer(claim)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    @transaction.atomic
    def reject(self, request, pk=None):
        claim = self.get_object()
        reason = request.data.get('reason', '')
        
        claim.status = 'rejected'
        if reason:
            claim.notes = f"Rejection reason: {reason}"
        claim.save()
        
        serializer = self.get_serializer(claim)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_status(self, request):
        user = request.user
        queryset = Claim.objects.all()
        
        if user.role != 'superadmin':
            queryset = queryset.filter(organization_id=user.organization_id)
        
        status_counts = queryset.values('status').annotate(count=Count('id'))
        return Response(status_counts)
