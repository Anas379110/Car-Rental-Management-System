from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from customers.models import Customer
from fleet.models import Branch, Vehicle


class Booking(models.Model):
    STATUS_CHOICES = [
        ("reserved", "Reserved"),
        ("active", "Active"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]
    # statuses that block the vehicle for other bookings
    BLOCKING_STATUSES = ["reserved", "active"]

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="bookings")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="bookings")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="bookings")
    start_date = models.DateField()
    end_date = models.DateField()
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="reserved")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.vehicle} -> {self.customer} ({self.start_date}..{self.end_date})"

    @property
    def rental_days(self):
        if not self.start_date or not self.end_date:
            return 0
        return (self.end_date - self.start_date).days

    @property
    def total_amount(self):
        rate = self.daily_rate if self.daily_rate is not None else (self.vehicle.daily_rate if self.vehicle_id else 0)
        return rate * self.rental_days

    @property
    def paid_amount(self):
        return sum(p.amount for p in self.payments.all())

    def clean(self):
        errors = {}
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            errors["end_date"] = "End date must be after the start date."
        if self.vehicle_id and self.branch_id and self.vehicle.branch_id != self.branch_id:
            errors["vehicle"] = "Vehicle belongs to a different branch."
        if self.customer_id and self.branch_id and self.customer.branch_id != self.branch_id:
            errors["customer"] = "Customer belongs to a different branch."
        if self.customer_id and self.customer.status == "blacklisted":
            errors["customer"] = "Blacklisted customers cannot make bookings."
        if errors:
            raise ValidationError(errors)

    @classmethod
    def overlapping(cls, *, vehicle, start, end, exclude_id=None):
        """Blocking bookings for this vehicle overlapping the [start, end) window."""
        qs = cls.objects.filter(
            vehicle=vehicle,
            status__in=cls.BLOCKING_STATUSES,
            start_date__lt=end,
            end_date__gt=start,
        )
        if exclude_id:
            qs = qs.exclude(id=exclude_id)
        return list(qs)

    def save(self, *args, **kwargs):
        if self.daily_rate is None and self.vehicle_id:
            self.daily_rate = self.vehicle.daily_rate
        super().save(*args, **kwargs)
        self._sync_vehicle_status()

    def _sync_vehicle_status(self):
        """Vehicle is 'rented' while it has a blocking booking covering today."""
        if not self.vehicle_id:
            return
        vehicle = self.vehicle
        if vehicle.status in ("maintenance", "retired"):
            return
        today = timezone.now().date()
        has_current = Booking.objects.filter(
            vehicle=vehicle,
            status__in=self.BLOCKING_STATUSES,
            start_date__lte=today,
            end_date__gt=today,
        ).exists()
        target = "rented" if has_current else "available"
        if vehicle.status != target:
            Vehicle.objects.filter(id=vehicle.id).update(status=target)


class Payment(models.Model):
    METHOD_CHOICES = [("cash", "Cash"), ("card", "Card"), ("transfer", "Transfer")]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_on = models.DateField(default=timezone.localdate)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default="cash")
    note = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-paid_on", "-id"]

    def __str__(self):
        return f"{self.amount} for booking {self.booking_id}"

    def clean(self):
        if self.amount is not None and self.amount <= 0:
            raise ValidationError({"amount": "Payment amount must be positive."})
