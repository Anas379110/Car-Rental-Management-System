from rest_framework import serializers

from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source="branch.name", read_only=True)

    class Meta:
        model = Customer
        fields = [
            "id", "branch", "branch_name", "full_name", "phone", "national_id",
            "driver_license_no", "license_expiry", "status", "notes", "registered_at",
        ]
        read_only_fields = ["id", "registered_at"]
