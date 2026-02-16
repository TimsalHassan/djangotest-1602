from django.contrib import admin
from .models import Procedure

@admin.register(Procedure)
class ProcedureAdmin(admin.ModelAdmin):
    list_display = ['procedure_code', 'procedure_type', 'claim', 'charged_amount', 'approved_amount', 'paid_amount']
    list_filter = ['procedure_type', 'created_at']
    search_fields = ['procedure_code', 'description']
    readonly_fields = ['created_at', 'updated_at']
