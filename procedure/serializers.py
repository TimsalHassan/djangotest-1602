from rest_framework import serializers
from .models import Procedure

class ProcedureSerializer(serializers.ModelSerializer):
    claim_number = serializers.CharField(source='claim.claim_number', read_only=True)
    
    class Meta:
        model = Procedure
        fields = ['id', 'claim', 'claim_number', 'procedure_code', 'procedure_type', 'description',
                  'charged_amount', 'approved_amount', 'paid_amount', 'procedure_date', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
