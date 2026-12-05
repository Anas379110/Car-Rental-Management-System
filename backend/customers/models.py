from django.db import models

from fleet.models import Branch


class Customer(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("blacklisted", "Blacklisted"),
    ]

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="customers")
    full_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=40, blank=True, default="")
    national_id = models.CharField(max_length=40, unique=True)
    driver_license_no = models.CharField(max_length=40, unique=True)
    license_expiry = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="active")
    notes = models.TextField(blank=True, default="")
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-registered_at"]

    def __str__(self):
        return self.full_name
