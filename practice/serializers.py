from rest_framework import serializers
from .models import Practice

class PracticeSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    region_name = serializers.CharField(source='region.name', read_only=True)
    
    class Meta:
        model = Practice
        fields = ['id', 'organization', 'organization_name', 'region_name', 'name', 
                  'address', 'city', 'state', 'phone', 'email', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

