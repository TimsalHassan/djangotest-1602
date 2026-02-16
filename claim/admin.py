from django.contrib import admin
from .models import Claim


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = [ 'patient', 'practice', 'status', 'total_amount', 'paid_amount']
    list_filter = ['organization', 'status', 'created_at']
    search_fields = [ 'patient__first_name', 'patient__last_name']
    readonly_fields = ['created_at', 'updated_at']

 