from django.db import models


class Branch(models.Model):
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=120, blank=True, default="")
    address = models.CharField(max_length=255, blank=True, default="")
    phone = models.CharField(max_length=40, blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Vehicle(models.Model):
    CATEGORY_CHOICES = [
        ("economy", "Economy"),
        ("compact", "Compact"),
        ("suv", "SUV"),
        ("luxury", "Luxury"),
        ("van", "Van"),
    ]
    TRANSMISSION_CHOICES = [("manual", "Manual"), ("automatic", "Automatic")]
    STATUS_CHOICES = [
        ("available", "Available"),
        ("rented", "Rented"),
        ("maintenance", "Maintenance"),
        ("retired", "Retired"),
    ]

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="vehicles")
    plate_number = models.CharField(max_length=30, unique=True)
    make = models.CharField(max_length=60, blank=True, default="")
    model = models.CharField(max_length=120, blank=True, default="")
    year = models.PositiveIntegerField(null=True, blank=True)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, default="economy")
    transmission = models.CharField(max_length=10, choices=TRANSMISSION_CHOICES, default="manual")
    seats = models.PositiveSmallIntegerField(default=5)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="available")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["plate_number"]

    def __str__(self):
        return f"{self.plate_number} ({self.make} {self.model})".strip()
