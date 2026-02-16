from django.db import transaction
from django.db.models import Sum, Count
from rest_framework.response import Response
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from django.utils import timezone

from ClaimsFlow.permissions import CanViewOrganizationData
from .models import Payment
from .serializers import PaymentSerializer

# Create your views here.

class PaymentViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, CanViewOrganizationData]
    
    def get_queryset(self):
        user = self.request.user
        queryset = Payment.objects.select_related('claim', 'organization', 'practice')
        
        if user.role != 'superadmin':
            queryset = queryset.filter(organization_id=user.organization_id)
        
        return queryset
    
    @transaction.atomic
    def perform_create(self, serializer):
        payment = serializer.save()
        claim = payment.claim
        claim.paid_amount = (claim.paid_amount or 0) + payment.amount
        if payment.procedure:
            payment.procedure.paid_amount = (payment.procedure.paid_amount or 0) + payment.amount
            payment.procedure.save()
        
        if claim.paid_amount >= claim.approved_amount:
            claim.status = 'paid'
            claim.paid_date = timezone.now().date()
        
        claim.save()
    
    @action(detail=False, methods=['get'])
    def payment_summary(self, request):
        user = request.user
        queryset = Payment.objects.all()
        
        if user.role != 'superadmin':
            queryset = queryset.filter(organization_id=user.organization_id)
        
        summary = queryset.aggregate(
            total_payments=Count('id'),
            total_amount=Sum('amount')
        )
        
        return Response(summary)
