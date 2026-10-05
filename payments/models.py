"""Payment attempts: one row per gateway interaction, linked to an order."""
from django.db import models


class Payment(models.Model):
    class Status(models.TextChoices):
        INITIATED = "initiated", "Initiated"
        VERIFIED = "verified", "Verified"
        FAILED = "failed", "Failed"

    order = models.ForeignKey("shop.Order", related_name="payments", on_delete=models.CASCADE)
    authority = models.CharField(max_length=80, blank=True)
    amount = models.PositiveIntegerField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.INITIATED)
    ref_id = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.pk} for order {self.order_id} ({self.status})"
