from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction
from django.db.models import Q, Sum, Count
from django.utils import timezone

from claims.models import Practice, Patient, Claim, Procedure, Payment
from claims.serializers import (
    PracticeSerializer, PatientSerializer, ClaimListSerializer, ClaimDetailSerializer,
    ClaimCreateUpdateSerializer, ProcedureSerializer, PaymentSerializer
)
from claims.permissions import CanViewOrganizationData, IsOrganizationOwner



class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['practice', 'organization', 'gender', 'is_active']
    search_fields = ['first_name', 'last_name', 'mrn', 'email']
    ordering_fields = ['created_at', 'last_name', 'first_name']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return Patient.objects.all()
        return Patient.objects.filter(organization_id=user.organization_id)
    
    def perform_create(self, serializer):
        serializer.save(organization_id=self.request.user.organization_id)


class ClaimViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['organization', 'practice', 'patient', 'status']
    search_fields = ['claim_number', 'patient__first_name', 'patient__last_name', 'insurance_provider']
    ordering_fields = ['created_at', 'service_date', 'total_amount', 'status']
    ordering = ['-created_at']
    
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


class ProcedureViewSet(viewsets.ModelViewSet):
    serializer_class = ProcedureSerializer
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['claim', 'procedure_type']
    search_fields = ['procedure_code', 'description']
    ordering_fields = ['created_at', 'charged_amount']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        queryset = Procedure.objects.select_related('claim')
        
        if user.role != 'superadmin':
            queryset = queryset.filter(claim__organization_id=user.organization_id)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save()


class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Payments
    
    When a payment is created, it automatically:
    1. Updates the claim's paid_amount
    2. Updates the procedure's paid_amount (if linked)
    3. Updates claim status to 'paid' if fully paid
    """
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['claim', 'organization', 'practice', 'payment_method']
    search_fields = ['payment_number', 'reference_number', 'payer_name']
    ordering_fields = ['created_at', 'payment_date', 'amount']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        queryset = Payment.objects.select_related('claim', 'organization', 'practice')
        
        if user.role != 'superadmin':
            queryset = queryset.filter(organization_id=user.organization_id)
        
        return queryset
    
    @transaction.atomic
    def perform_create(self, serializer):
        """
        Create payment and update related claim/procedure data.
        This signal-like behavior updates amounts when payment is created.
        """
        payment = serializer.save()
        
        # Update claim paid_amount
        claim = payment.claim
        claim.paid_amount = (claim.paid_amount or 0) + payment.amount
        
        # Update procedure paid_amount if linked
        if payment.procedure:
            payment.procedure.paid_amount = (payment.procedure.paid_amount or 0) + payment.amount
            payment.procedure.save()
        
        # Update claim status if fully paid
        if claim.paid_amount >= claim.approved_amount:
            claim.status = 'paid'
            claim.paid_date = timezone.now().date()
        
        claim.save()
    
    @action(detail=False, methods=['get'])
    def payment_summary(self, request):
        """
        Get payment summary for current organization.
        """
        user = request.user
        queryset = Payment.objects.all()
        
        if user.role != 'superadmin':
            queryset = queryset.filter(organization_id=user.organization_id)
        
        summary = queryset.aggregate(
            total_payments=Count('id'),
            total_amount=Sum('amount')
        )
        
        return Response(summary)
