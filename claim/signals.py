from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from .models import Payment


@receiver(post_save, sender=Payment)
@transaction.atomic
def update_claim_status_on_payment(sender, instance, created, **kwargs):
    if created:
        claim = instance.claim
        
        claim.paid_amount = (claim.paid_amount or 0) + instance.amount
        
        if instance.procedure:
            instance.procedure.paid_amount = (instance.procedure.paid_amount or 0) + instance.amount
            instance.procedure.save()
        
        if claim.paid_amount >= claim.approved_amount and claim.status != 'paid':
            claim.status = 'paid'
            from django.utils import timezone
            claim.paid_date = timezone.now().date()
        
        claim.save()
