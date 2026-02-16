from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth import get_user_model
from organization.models import Organization

# Create your models here.
# CustomUser = get_user_model()


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('superadmin', 'Super Admin'),
        ('orgadmin', 'Organization Admin'),
        ('practiceuser', 'Practice User'),
    ]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='practiceuser')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_superadmin(self):
        return self.role == 'superadmin'

    def is_orgadmin(self):
        return self.role == 'orgadmin'

    def is_practiceuser(self):
        return self.role == 'practiceuser'

