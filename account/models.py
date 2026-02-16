from django.db import models
from django.utils import timezone
from accounts.models import Organization, Region, CustomUser


class Practice(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='practices')
    region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True, related_name='practices')
    name = models.CharField(max_length=255)
    slug = models.SlugField()
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    license_number = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('organization', 'slug')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.organization.name})"


class Patient(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    practice = models.ForeignKey(Practice, on_delete=models.CASCADE, related_name='patients')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='patients')
    mrn = models.CharField(max_length=50, unique=True)  # Medical Record Number
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    date_of_birth = models.DateField()
    ssn = models.CharField(max_length=20, unique=True)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('organization', 'mrn')

    def __str__(self):
        return f"{self.first_name} {self.last_name} (MRN: {self.mrn})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Claim(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('paid', 'Paid'),
        ('voided', 'Voided'),
    ]
    
    practice = models.ForeignKey(Practice, on_delete=models.CASCADE, related_name='claims')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='claims')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='claims')
    claim_number = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Insurance info
    insurance_provider = models.CharField(max_length=255)
    policy_number = models.CharField(max_length=50)
    group_number = models.CharField(max_length=50, blank=True)
    
    # Financial
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Dates
    service_date = models.DateField()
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


class Procedure(models.Model):
    PROCEDURE_TYPES = [
        ('consultation', 'Consultation'),
        ('lab_test', 'Lab Test'),
        ('xray', 'X-Ray'),
        ('ultrasound', 'Ultrasound'),
        ('ct_scan', 'CT Scan'),
        ('surgery', 'Surgery'),
        ('physical_therapy', 'Physical Therapy'),
        ('medication', 'Medication'),
        ('other', 'Other'),
    ]
    
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='procedures')
    procedure_code = models.CharField(max_length=20)  # CPT code
    procedure_type = models.CharField(max_length=50, choices=PROCEDURE_TYPES)
    description = models.TextField()
    
    # Financial
    charged_amount = models.DecimalField(max_digits=12, decimal_places=2)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Dates
    procedure_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_procedure_type_display()} - {self.procedure_code}"


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('check', 'Check'),
        ('ach', 'ACH Transfer'),
        ('wire', 'Wire Transfer'),
        ('credit_card', 'Credit Card'),
        ('other', 'Other'),
    ]
    
    claim = models.ForeignKey(Claim, on_delete=models.CASCADE, related_name='payments')
    procedure = models.ForeignKey(Procedure, on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='payments')
    practice = models.ForeignKey(Practice, on_delete=models.CASCADE, related_name='payments')
    
    payment_number = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    
    # Reference info
    reference_number = models.CharField(max_length=100, blank=True)
    payer_name = models.CharField(max_length=255)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment {self.payment_number} - ${self.amount}"
