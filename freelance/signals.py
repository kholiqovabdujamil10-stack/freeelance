from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import *


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=Proposal)
def reject_other_proposals(sender, instance, **kwargs):
    if instance.status == 'accepted':
        Proposal.objects.filter(order=instance.order, status='pending').exclude(id=instance.id).update(status='rejected')


@receiver(post_save, sender=Order)
def update_completed_orders(sender, instance, **kwargs):
    if instance.status == 'done' and instance.executor:
        count = Order.objects.filter(executor=instance.executor, status='done').count()
        Profile.objects.filter(user=instance.executor).update(completed_orders=count)