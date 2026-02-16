from django.db import models
from organization.models import Organization

# Create your models here.

class Practice(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='practice')
    name = models.CharField(max_length=255)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.organization.name})"
