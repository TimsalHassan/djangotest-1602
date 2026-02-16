from django.db import models
from claim.models import Claim
from procedure.models import Procedure
from organization.models import Organization
from practice.models import Practice

# Create your models here.

class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('check', 'Check'),
        ('cash', 'Cash'),
        ('credit_card', 'Credit Card'),
        ('other', 'Other'),
    ]
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='payments')
    procedure = models.ForeignKey(Procedure, on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='payments')
    practice = models.ForeignKey(Practice, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    payer_name = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment {self.payment_number} - ${self.amount}"
