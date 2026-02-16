from django.db import models
from django.conf import settings
from django.contrib.auth.models import User

# Create your models here.
class Organiztaion(models.Model):
    name = models.CharField(max_length=20)
    address = models.CharField(max_length=30, blank=True, null=True)
    location = models.CharField(max_length=30, blank=True, null=True)


class Practice(models.Model):
    organiztaion = models.ForeignKey("Organiztaion", on_delete= models.CASCADE, related_name="practice")
    name = models.CharField(max_length=20)
    address = models.CharField(max_length=30, blank=True, null=True)

class Patient(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("completed", "Completed"),
    )
    users = models.OneToOneField(User, on_delete=models.CASCADE, related_name="patients")
    name = models.CharField()
    phone = models.CharField()
    age = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    reason = models.TextField()


class Claim(models.Models):
    patient = models.ManyToOne(Patient, on_delete = models.CASCADE, related_name="claims")
    practice = models.ForeignKey(Practice, on_delete=models.CASCADE, related_name="claims")

class Procedure(models.Model):
    PROCEDURE_TYPES = [
        ('lab_test', 'Lab Test'),
        ('xray', 'X-Ray'),
        ('ultrasound', 'Ultrasound'),
        ('ct_scan', 'CT Scan'),
        ('surgery', 'Surgery'),
        ('other', 'Other'),
    ]
    name = models.CharField(max_length=20)
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='procedures')
    procedure_code = models.CharField(max_length=20)  # CPT code
    procedure_type = models.CharField(max_length=50, choices=PROCEDURE_TYPES)
    description = models.TextField()
    
    # Financial
    charged_amount = models.DecimalField(max_digits=12, decimal_places=2)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Dates
    procedure_date = models.DateField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
    