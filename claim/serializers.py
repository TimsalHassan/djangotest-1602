from rest_framework import serializers
from .models import Claim
from procedure.serializers import ProcedureSerializer
from payment.serializers import PaymentSerializer

class ClaimListSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    practice_name = serializers.CharField(source='practice.name', read_only=True)
    
    class Meta:
        model = Claim
        fields = ['id', 'patient', 'patient_name', 'practice', 'practice_name',
                  'status', 'total_amount', 'approved_amount', 'paid_amount',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ClaimDetailSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    practice_name = serializers.CharField(source='practice.name', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    procedures = ProcedureSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    is_fully_paid = serializers.SerializerMethodField()
    remaining_balance = serializers.SerializerMethodField()
    
    class Meta:
        model = Claim
        fields = ['id', 'patient', 'patient_name', 'practice', 'practice_name',
                  'organization', 'organization_name', 'status',
                  'total_amount', 'approved_amount', 'paid_amount',
                  'submitted_date', 'approval_date', 'paid_date', 'notes', 'procedures', 'payments',
                  'is_fully_paid', 'remaining_balance', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'procedures', 'payments']
    
    def get_is_fully_paid(self, obj):
        return obj.is_fully_paid()
    
    def get_remaining_balance(self, obj):
        return str(obj.remaining_balance())


class ClaimCreateUpdateSerializer(serializers.ModelSerializer):    
    class Meta:
        model = Claim
        fields = ['id', 'practice', 'patient', 'status', 'insurance_provider',
                  'total_amount', 'approved_amount', 'paid_amount',
                  'submitted_date', 'approval_date', 'paid_date', 'notes']
        read_only_fields = ['id']
    
    def create(self, validated_data):
        validated_data['organization_id'] = self.context['request'].user.organization_id
        return super().create(validated_data)
