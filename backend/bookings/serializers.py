from rest_framework import serializers

from .models import Booking, Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "booking", "amount", "paid_on", "method", "note", "created_at"]
        read_only_fields = ["id", "booking", "created_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Payment amount must be positive.")
        return value


class BookingSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source="branch.name", read_only=True)
    vehicle_plate = serializers.CharField(source="vehicle.plate_number", read_only=True)
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    rental_days = serializers.ReadOnlyField()
    total_amount = serializers.ReadOnlyField()
    paid_amount = serializers.ReadOnlyField()
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id", "branch", "branch_name", "vehicle", "vehicle_plate", "customer",
            "customer_name", "start_date", "end_date", "daily_rate", "status",
            "notes", "rental_days", "total_amount", "paid_amount", "payments", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        instance = self.instance
        def val(key):
            return attrs.get(key, getattr(instance, key) if instance else None)

        branch = val("branch")
        vehicle = val("vehicle")
        customer = val("customer")
        start = val("start_date")
        end = val("end_date")
        status = val("status") or "reserved"

        errors = {}
        if start and end and end <= start:
            errors["end_date"] = "End date must be after the start date."
        if branch and vehicle and vehicle.branch_id != branch.id:
            errors["vehicle"] = "Vehicle belongs to a different branch."
        if branch and customer and customer.branch_id != branch.id:
            errors["customer"] = "Customer belongs to a different branch."
        if customer and customer.status == "blacklisted":
            errors["customer"] = "Blacklisted customers cannot make bookings."
        if vehicle and vehicle.status in ("maintenance", "retired"):
            errors["vehicle"] = f"Vehicle is {vehicle.status} and cannot be booked."
        if errors:
            raise serializers.ValidationError(errors)

        if vehicle and start and end and status in Booking.BLOCKING_STATUSES:
            exclude_id = instance.id if instance else None
            if Booking.overlapping(vehicle=vehicle, start=start, end=end, exclude_id=exclude_id):
                raise serializers.ValidationError(
                    {"vehicle": "Vehicle already has a booking overlapping this period."}
                )
        return attrs
