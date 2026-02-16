from django.db import models
from claim.models import Claim

# Create your models here.

class Procedure(models.Model):
    PROCEDURE_TYPES = [
        ('lab_test', 'Lab Test'),
        ('xray', 'X-Ray'),
        ('ultrasound', 'Ultrasound'),
        ('surgery', 'Surgery'),
        ('other', 'Other'),
    ]
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='procedure')
    procedure_code = models.CharField(max_length=20)  # CPT code
    procedure_type = models.CharField(max_length=50, choices=PROCEDURE_TYPES)
    description = models.TextField()
    charged_amount = models.DecimalField(max_digits=12, decimal_places=2)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    procedure_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
