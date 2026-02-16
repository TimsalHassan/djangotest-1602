from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [ 'claim', 'amount', 'payment_date', 'payment_method', 'payer_name']
    list_filter = ['payment_method', 'payment_date', 'created_at']
    search_fields = ['payment_number', 'payer_name']
    readonly_fields = ['created_at', 'updated_at']
