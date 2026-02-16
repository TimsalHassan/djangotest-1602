from django.db import models
from practice.models import Practice
from patient.models import Patient
from organization.models import Organization
# Create your models here.

class Claim(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]
    practice = models.ForeignKey(Practice, on_delete=models.CASCADE, related_name='claim')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='claim')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='claim')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    insurance_provider = models.CharField(max_length=255)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    submitted_date = models.DateField(null=True, blank=True)
    approval_date = models.DateField(null=True, blank=True)
    paid_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Claim {self.claim_number} - {self.patient.full_name}"
    
    def is_fully_paid(self):
        return self.paid_amount >= self.total_amount
    
    def remaining_balance(self):
        return self.approved_amount - self.paid_amount
