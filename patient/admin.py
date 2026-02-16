from django.contrib import admin
from .models import  Patient



@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'practice', 'phone', 'gender']
    list_filter = ['organization', 'practice', 'gender', 'created_at']
    search_fields = ['first_name', 'last_name', 'email']
    readonly_fields = ['created_at', 'updated_at']

